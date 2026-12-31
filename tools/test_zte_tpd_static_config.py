#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare static configuration reads with mocked transport and mutexes."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import re
import struct

from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from test_zte_tpd_buffer_copy import BufferCopy, CODE, MEM, STACK, STUB, STOP, arm

TCM, TRANSPORT, OUTPUT, DATA = (MEM + n for n in (0x8000, 0xb000, 0xc000, 0xd000))
CALLBACK = STUB + 0xe00
NAME = "syna_tcm_get_static_config"


def put(uc, address, fmt, *values):
    uc.mem_write(address, struct.pack(fmt, *values))


def string_at(uc, address):
    return bytes(uc.mem_read(address, 256)).split(b"\0", 1)[0].decode("ascii")


class StaticConfig(BufferCopy):
    extra_stubs = ("syna_tcm_buf_lock", "syna_tcm_buf_unlock", "syna_tcm_buf_unlock_0")

    def __init__(self, path, symbol=NAME):
        super().__init__(path, 0, symbol)
        uc = self.uc
        uc.mem_write(CALLBACK - 4, struct.pack("<II", 0x24203a8e, 0xd65f03c0))
        # The stock object branches directly to its local unlock copy.
        with path.open("rb") as f:
            elf = ELFFile(f)
            syms = elf.get_section_by_name(".symtab")
            selected = (syms.get_symbol_by_name(symbol) or [])[0]
            targets = {CODE + s["st_value"]: name for name in self.extra_stubs
                       for s in syms.get_symbol_by_name(name) or []
                       if s["st_shndx"] == selected["st_shndx"]}
            for pc in range(self.start, self.start + selected["st_size"], 4):
                word, = struct.unpack("<I", uc.mem_read(pc, 4))
                if word == 0xd4304500:
                    uc.hook_add(UC_HOOK_CODE, self.trap, begin=pc, end=pc)
                if word & 0xfc000000 != 0x94000000:
                    continue
                delta = word & 0x03ffffff
                if delta & 0x02000000:
                    delta -= 0x04000000
                target = pc + delta * 4
                if target in targets:
                    stub = STUB + 0xc00 + 4 * len(self.stubs)
                    self.stubs[stub] = targets[target]
                    uc.mem_write(stub, struct.pack("<I", 0xd65f03c0))
                    uc.mem_write(pc, struct.pack("<I", 0x94000000 | (((stub - pc) >> 2) & 0x03ffffff)))

    def trap(self, uc, pc, size, ctx):
        self.trapped = True
        uc.emu_stop()

    def service(self, uc, pc, size, ctx):
        if pc == CALLBACK:
            args = tuple(uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(6))
            self.calls.append(("write_message", *args))
            uc.reg_write(arm.UC_ARM64_REG_X0, self.result & 0xffffffffffffffff)
            return
        name = self.stubs[pc]
        if name == "_printk":
            fmt = string_at(uc, uc.reg_read(arm.UC_ARM64_REG_X0))
            function = string_at(uc, uc.reg_read(arm.UC_ARM64_REG_X1))
            n = len(re.findall(r"%[0-9]*[dx]", fmt))
            values = tuple(uc.reg_read(arm.UC_ARM64_REG_X0 + i) & 0xffffffff for i in range(2, 2 + n))
            self.calls.append((name, fmt, function, values))
            uc.reg_write(arm.UC_ARM64_REG_X0, 0)
        elif name in self.extra_stubs:
            buf = uc.reg_read(arm.UC_ARM64_REG_X0)
            depth = bytes(uc.mem_read(buf + 0x40, 1))[0]
            if name == "syna_tcm_buf_lock":
                if depth:
                    self.calls.append(("_printk", "\0013[error] %s: Buffer access out-of balance, %d\n",
                                       "syna_tcm_buf_lock", (depth,)))
                self.calls.append(("mutex_lock", buf + 0x10))
                uc.mem_write(buf + 0x40, bytes([(depth + 1) & 255]))
            else:
                if depth != 1:
                    self.calls.append(("_printk", "\0013[error] %s: Buffer access out-of balance, %d\n",
                                       "syna_tcm_buf_unlock", (depth,)))
                uc.mem_write(buf + 0x40, bytes([(depth - 1) & 255]))
                self.calls.append(("mutex_unlock", buf + 0x10))
            uc.reg_write(arm.UC_ARM64_REG_X0, 0)
        else:
            super().service(uc, pc, size, ctx)

    def run_config(self, present, mode, delay, flags, required, length, actual, capacity,
                   output, source, result, depth, valid_cfi=True):
        uc = self.uc
        self.calls, self.result, self.trapped = [], result, False
        put(uc, CALLBACK - 4, "<I", 0x24203a8e if valid_cfi else 0)
        uc.mem_write(TCM, bytes(0x2400))
        uc.mem_write(TRANSPORT, bytes(0x40))
        uc.mem_write(OUTPUT, bytes([0xa5]) * 64)
        uc.mem_write(DATA, bytes(range(64)))
        put(uc, TCM + 9, "<B", mode)
        put(uc, TCM + 0x48, "<Q", TRANSPORT)
        put(uc, TRANSPORT + 0x14, "<B", flags)
        put(uc, TCM + 0xb4, "<H", required)
        put(uc, TCM + 0x20c, "<I", 37)
        put(uc, TCM + 0x398, "<Q", CALLBACK)
        put(uc, TCM + 0x148, "<QII", DATA if source else 0, capacity, actual)
        put(uc, TCM + 0x188, "<B", depth)
        for reg, value in ((arm.UC_ARM64_REG_X0, TCM if present else 0),
                           (arm.UC_ARM64_REG_X1, OUTPUT if output else 0),
                           (arm.UC_ARM64_REG_X2, length), (arm.UC_ARM64_REG_X3, delay),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0xfff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.start, STOP, count=10000)
        if self.trapped:
            return ("cfi_trap", self.calls.copy())
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Static configuration did not return")
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                bytes(uc.mem_read(TCM + 0x148, 0x48)).hex(),
                bytes(uc.mem_read(OUTPUT, 64)).hex())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    old, new = StaticConfig(a.stock), StaticConfig(a.candidate)
    cases = itertools.chain([(False, 1, 0, 0, 0, 0, 0, 0, False, False, 0, 0),
                             (True, 1, 7, 1, 0, 4, 4, 4, True, True, 0, 0, False)],
        ((True, *case) for case in itertools.product(
            (0, 1, 2), (0, 7), (0, 1), (0, 4, 17), (0, 4, 16), (0, 4, 17),
            (0, 4, 16), (False, True), (False, True), (-5, 0, 7), (0, 1, 255))))
    count, failed, examples = 0, 0, []
    for case in cases:
        x, y = old.run_config(*case), new.run_config(*case)
        count += 1
        if x != y:
            failed += 1
            if len(examples) < 5:
                examples.append({"case": case, "stock": x, "candidate": y})
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-failed, match=not failed,
                          examples=examples, device_access=False,
                          scope="Mocked command, response buffer, mutexes and logging"), indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
