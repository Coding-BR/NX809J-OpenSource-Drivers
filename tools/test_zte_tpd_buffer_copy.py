#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the return-valued buffer copy in ARM64 with mocked kernel services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm

CODE, STR, ROD, STACK, STUB, MEM = (i << 20 for i in range(1, 7))
DST, SRC, DDATA, SDATA, ALLOC, DEVICE = (MEM + i * 0x1000 for i in range(1, 7))
STOP = STUB + 0xff0


class BufferCopy:
    def __init__(self, path, index, symbol="syna_tcm_buf_copy"):
        self.uc = uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        for base, size in ((STACK, 0x10000), (STUB, 0x1000), (MEM, 0x10000)):
            uc.mem_map(base, size)
        with path.open("rb") as f:
            elf = ELFFile(f)
            if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
                raise ValueError("Expected little-endian AArch64")
            symtab = elf.get_section_by_name(".symtab")
            syms = sorted((s for s in symtab.get_symbol_by_name(symbol) or []
                           if s["st_info"]["type"] == "STT_FUNC"),
                          key=lambda s: s["st_value"])
            if index < 0:
                syms = [s for s in syms if s["st_size"] >= 800]
                if not syms:
                    raise ValueError("No return-valued copy found")
                index = 0
            selected = syms[index]
            text_index = selected["st_shndx"]
            text = elf.get_section(text_index)
            bases = {text_index: CODE}
            sections = [(text, CODE)]
            section_bases = [(".rodata.str1.1", STR), (".rodata", ROD)]
            if getattr(self, "data_symbols", {}):
                section_bases.extend(((".bss", 0x700000), (".data", 0x800000),
                                      (".codetag.alloc_tags", 0xb000000), ("alloc_tags", 0xb100000)))
            for name, base in section_bases:
                section = elf.get_section_by_name(name)
                if section and section["sh_size"]:
                    bases[elf.get_section_index(name)] = base
                    sections.append((section, base))
            for section, base in sections:
                uc.mem_map(base, (section["sh_size"] + 4095) & ~4095)
                uc.mem_write(base, bytes(section["sh_size"]) if section["sh_type"] == "SHT_NOBITS" else section.data())
            start, size = CODE + selected["st_value"], selected["st_size"]
            self.start = start
            self.stubs = {}
            for relsec in elf.iter_sections():
                if relsec["sh_type"] != "SHT_RELA" or relsec["sh_info"] != text_index:
                    continue
                for rel in relsec.iter_relocations():
                    pc = CODE + rel["r_offset"]
                    if not start <= pc < start + size:
                        continue
                    sym = symtab.get_symbol(rel["r_info_sym"])
                    kind = rel["r_info_type"]
                    if sym.name in getattr(self, "data_symbols", {}) and sym["st_shndx"] == "SHN_UNDEF":
                        target = self.data_symbols[sym.name] + rel["r_addend"]
                    elif sym.name in ("_printk", "mutex_lock", "mutex_unlock", "memcpy",
                                    "memset", "syna_request_managed_device", "devm_kfree",
                                    "devm_kmalloc") or sym.name in getattr(self, "extra_stubs", ()):
                        target = STUB + 4 * len(self.stubs)
                        self.stubs[target] = sym.name
                    else:
                        target = bases[sym["st_shndx"]] + sym["st_value"] + rel["r_addend"]
                    word, = struct.unpack("<I", uc.mem_read(pc, 4))
                    if kind in (282, 283):
                        word = (word & ~0x3ffffff) | (((target - pc) >> 2) & 0x3ffffff)
                    elif kind == 275:
                        delta = (target >> 12) - (pc >> 12)
                        word = (word & ~0x60ffffe0) | ((delta & 3) << 29) | (((delta >> 2) & 0x7ffff) << 5)
                    elif kind in (277, 278, 284, 285, 286):
                        shift = {277: 0, 278: 0, 284: 1, 285: 2, 286: 3}[kind]
                        if target % (1 << shift):
                            raise ValueError("Misaligned relocation")
                        word = (word & ~0x003ffc00) | (((target & 4095) >> shift) << 10)
                    else:
                        raise ValueError(f"Unsupported relocation {kind}")
                    uc.mem_write(pc, struct.pack("<I", word))
        uc.mem_write(STUB, struct.pack("<I", 0xd65f03c0) * len(self.stubs))
        uc.hook_add(UC_HOOK_CODE, self.service, begin=STUB, end=STUB + 0xfff)

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, n = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
        result = 0
        if name in ("mutex_lock", "mutex_unlock"):
            self.calls.append((name, x))
        elif name == "syna_request_managed_device":
            available = self.devices[min(self.device_index, len(self.devices) - 1)]
            self.device_index += 1
            self.calls.append((name, available))
            result = DEVICE if available else 0
        elif name == "devm_kfree":
            self.calls.append((name, x, y))
        elif name == "devm_kmalloc":
            self.calls.append((name, x, y, n))
            result = 0 if self.fail_alloc else ALLOC
        elif name == "memcpy":
            if n > 256:
                raise ValueError("Unsafe simulated copy")
            self.calls.append((name, x, y, n))
            if n:
                uc.mem_write(x, bytes(uc.mem_read(y, n)))
            result = x
        elif name == "memset":
            if n > 256:
                raise ValueError("Unsafe simulated clear")
            self.calls.append((name, x, y, n))
            if n:
                uc.mem_write(x, bytes([y & 255]) * n)
            result = x
        elif name == "_printk":
            def read_string(address):
                data = bytes(uc.mem_read(address, 256))
                return data.split(b"\0", 1)[0].decode("ascii")
            fmt, function = read_string(x), read_string(y)
            values = tuple(uc.reg_read(arm.UC_ARM64_REG_X0 + i) & 0xffffffff
                           for i in range(2, 2 + fmt.count("%d")))
            self.calls.append((name, fmt, function, values))
        else:
            raise ValueError("Unexpected service " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result)

    def run(self, dst_size, src_size, length, dst_ptr, src_ptr, devices, fail_alloc,
            dst_depth, src_depth):
        uc = self.uc
        self.calls, self.devices, self.device_index, self.fail_alloc = [], devices, 0, fail_alloc
        uc.mem_write(DST, bytes(0x48))
        uc.mem_write(SRC, bytes(0x48))
        uc.mem_write(DST, struct.pack("<QII", DDATA if dst_ptr else 0, dst_size, 3))
        uc.mem_write(SRC, struct.pack("<QII", SDATA if src_ptr else 0, src_size, length))
        uc.mem_write(DST + 0x40, bytes([dst_depth]))
        uc.mem_write(SRC + 0x40, bytes([src_depth]))
        uc.mem_write(DDATA, bytes([0xa5]) * 64)
        uc.mem_write(SDATA, bytes(range(64)))
        uc.mem_write(ALLOC, bytes(64))
        uc.reg_write(arm.UC_ARM64_REG_X0, DST)
        uc.reg_write(arm.UC_ARM64_REG_X1, SRC)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0xfff0)
        uc.emu_start(self.start, STOP, count=5000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Copy did not return")
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                *(bytes(uc.mem_read(addr, size)).hex() for addr, size in
                  ((DST, 16), (DST + 0x40, 1), (SRC, 16), (SRC + 0x40, 1),
                   (DDATA, 64), (SDATA, 64), (ALLOC, 64))))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    p.add_argument("--stock-index", type=int, default=-1)
    p.add_argument("--candidate-index", type=int, default=-1)
    p.add_argument("--candidate-symbol", default="syna_tcm_buf_copy")
    p.add_argument("--ignore-return", action="store_true")
    p.add_argument("--boundaries-only", action="store_true")
    a = p.parse_args()
    old = BufferCopy(a.stock, a.stock_index)
    new = BufferCopy(a.candidate, a.candidate_index, a.candidate_symbol)
    failures, count, failed = [], 0, 0
    cases = itertools.product((0, 4, 16, 32), (0, 4, 16, 32), (0, 1, 4, 8, 16, 32),
                              (False, True), (False, True),
                              ((False, False), (False, True), (True, False), (True, True)),
                              (False, True), (0, 1, 255), (0, 1, 255))
    # Large lengths exercise the allocation guard and 32-bit wrap without
    # allocating or copying a large buffer. Allocation is forced to fail.
    boundaries = itertools.product((0, 4, 32), (0, 32),
                                   (0x7ffffffe, 0x7fffffff, 0x80000000, 0xffffffff),
                                   (False, True), (False, True),
                                   ((False, False), (False, True), (True, True)),
                                   (True,), (0, 255), (0, 255))
    # A wrapped length with a nonzero capacity requires a valid destination
    # pointer even when the original clears the existing buffer.
    boundaries = (case for case in boundaries if case[3] or case[0] == 0)
    for case in itertools.chain(() if a.boundaries_only else cases, boundaries):
        x, y = old.run(*case), new.run(*case)
        if a.ignore_return:
            x, y = x[1:], y[1:]
        count += 1
        if x != y:
            failed += 1
            if len(failures) < 5:
                failures.append({"case": case, "stock": x, "candidate": y})
    print(json.dumps({"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                      "case_count": count, "passed": count - failed, "match": not failed, "examples": failures,
                      "scope": ("Copy side effects, return ignored, distinct buffers and mocked kernel services"
                                if a.ignore_return else "Return-valued copy, distinct buffers and mocked locks, allocation and memory services"),
                      "device_access": False}, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
