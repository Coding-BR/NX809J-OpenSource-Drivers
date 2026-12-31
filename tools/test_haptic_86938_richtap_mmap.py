#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare RichTap mmap policy and remap arguments with mocked kernel services."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm

CODE, SERVICE, DATA, STACK, STOP = 0x100000, 0x200000, 0x300000, 0x400000, 0x500000
STOCK_SHA = "05e946134e27ef741fcbb67cdb2dcc93bf9a75f439fa341178459c3e8825187e"
TARGETS = {"memstart_addr": DATA + 0x7000, "kimage_voffset": DATA + 0x7010,
           "vm_get_page_prot": SERVICE, "remap_pfn_range": SERVICE + 16, "_dev_err": SERVICE + 32}


def extract(path):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64")
        sym = next(s for s in elf.get_section_by_name(".symtab").iter_symbols()
                   if s.name == "richtap_file_mmap")
        idx, start, size = sym["st_shndx"], sym["st_value"], sym["st_size"]
        code = bytearray(elf.get_section(idx).data()[start:start + size])
        for rels in elf.iter_sections():
            if rels["sh_type"] != "SHT_RELA" or rels["sh_info"] != idx:
                continue
            table = elf.get_section(rels["sh_link"])
            for rel in rels.iter_relocations():
                pos = rel["r_offset"] - start
                if not 0 <= pos < size:
                    continue
                target_sym = table.get_symbol(rel["r_info_sym"])
                if target_sym.name:
                    target = TARGETS[target_sym.name] + rel["r_addend"]
                else:
                    section = elf.get_section(target_sym["st_shndx"])
                    if section.name != ".rodata.str1.1":
                        raise ValueError("Unexpected anonymous reference")
                    string = section.data()[rel["r_addend"]:].split(b"\0", 1)[0]
                    if string != b"Error mmap failed\n":
                        raise ValueError("Unexpected log string")
                    target = DATA + 0x8000
                kind = rel["r_info_type"]
                word, = struct.unpack_from("<I", code, pos)
                if kind == 275:
                    delta = (target >> 12) - ((CODE + pos) >> 12)
                    word = (word & ~0x60ffffe0) | ((delta & 3) << 29) | (((delta >> 2) & 0x7ffff) << 5)
                elif kind == 277:
                    word = (word & ~0x003ffc00) | ((target & 4095) << 10)
                elif kind == 286:
                    word = (word & ~0x003ffc00) | (((target & 4095) >> 3) << 10)
                elif kind == 283:
                    word = (word & 0xfc000000) | (((target - (CODE + pos)) >> 2) & 0x3ffffff)
                else:
                    raise ValueError("Unexpected relocation " + str(kind))
                struct.pack_into("<I", code, pos, word)
        # Apply only the kernel's ALWAYS_SYSTEM alt_cb_patch_nops alternative.
        # The stock object contains an unpatched branch at this site.
        alt = elf.get_section_by_name(".altinstructions")
        rels = elf.get_section_by_name(".rela.altinstructions")
        if alt is not None and rels is not None:
            table = elf.get_section(rels["sh_link"])
            entries = {r["r_offset"]: r for r in rels.iter_relocations()}
            for entry in range(0, alt["sh_size"], 12):
                orig, callback = entries.get(entry), entries.get(entry + 4)
                if orig is None or callback is None:
                    continue
                source = table.get_symbol(orig["r_info_sym"])
                dest = source["st_value"] + orig["r_addend"]
                if source["st_shndx"] != idx or not start <= dest < start + size:
                    continue
                cap, orig_len, _ = struct.unpack_from("<HBB", alt.data(), entry + 8)
                cb = table.get_symbol(callback["r_info_sym"])
                if cap == 0x8001 and orig_len == 4 and cb.name == "alt_cb_patch_nops":
                    struct.pack_into("<I", code, dest - start, 0xd503201f)
                    continue
                # Other alternatives in this function replace a NOP with a
                # branch to the next instruction, which has the same effect.
                replacement = cb["st_value"] + callback["r_addend"]
                if cb["st_shndx"] != idx or orig_len != 4:
                    raise ValueError("Unsupported CPU alternative in callback")
                word, = struct.unpack_from("<I", elf.get_section(idx).data(), replacement)
                imm = word & 0x3ffffff
                if imm & (1 << 25):
                    imm -= 1 << 26
                original, = struct.unpack_from("<I", code, dest - start)
                if original != 0xd503201f or word >> 26 != 5 or replacement + imm * 4 != dest + 4:
                    raise ValueError("Nontrivial CPU alternative in callback")
        return bytes(code)


def run(code, buf_offset, dev_offset, flags, size, valid_prot, remap_result):
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for addr, length in ((CODE, 0x2000), (SERVICE, 0x1000), (DATA, 0x10000),
                         (STACK, 0x4000), (STOP, 0x1000)):
        uc.mem_map(addr, length)
    uc.mem_write(CODE, code)
    for addr in (SERVICE, SERVICE + 16, SERVICE + 32):
        uc.mem_write(addr, struct.pack("<I", 0xd65f03c0))
    def put(addr, val):
        uc.mem_write(addr, struct.pack("<Q", val & 0xffffffffffffffff))
    task, mm, file, haptic, vma = (DATA + x for x in (0x1000, 0x2000, 0x3000, 0x4000, 0x5000))
    start, buf = 0x70000000, 0xffffffc000100000
    prot = (flags | 0xfb) ^ 0x12345000
    put(task + 0x688, mm)
    put(mm + 0x128, flags)
    put(file + 0x20, haptic)
    put(haptic + buf_offset, buf)
    put(haptic + dev_offset, DATA + 0x6000)
    put(vma, start)
    put(vma + 8, start + size)
    put(vma + 0x18, prot if valid_prot else prot ^ 1)
    put(DATA + 0x7000, 0x80000000)
    put(DATA + 0x7010, 0xffffffbf80000000)
    uc.mem_write(DATA + 0x8000, b"Error mmap failed\n\0")
    uc.reg_write(arm.UC_ARM64_REG_SP_EL0, task)
    uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
    uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
    uc.reg_write(arm.UC_ARM64_REG_X0, file)
    uc.reg_write(arm.UC_ARM64_REG_X1, vma)
    events = []

    def service(machine, pc, length, context):
        regs = [machine.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(5)]
        if pc == SERVICE:
            events.append(["vm_get_page_prot", regs[0]])
            result = regs[0] ^ 0x12345000
        elif pc == SERVICE + 16:
            events.append(["remap_pfn_range", *regs])
            result = remap_result & 0xffffffff
        else:
            if regs[0] != DATA + 0x6000 or regs[1] != DATA + 0x8000:
                raise AssertionError("Unexpected error log arguments")
            events.append(["dev_err"])
            result = 0
        machine.reg_write(arm.UC_ARM64_REG_X0, result)

    def system_register(machine, address, length, context):
        word, = struct.unpack("<I", machine.mem_read(address, 4))
        if word & 0xffffffe0 == 0xd5384100:
            reg = getattr(arm, "UC_ARM64_REG_X" + str(word & 31))
            machine.reg_write(reg, task)
            machine.reg_write(arm.UC_ARM64_REG_PC, address + 4)
        elif word in (0xd503233f, 0xd50323bf):
            machine.reg_write(arm.UC_ARM64_REG_PC, address + 4)

    uc.hook_add(UC_HOOK_CODE, system_register, begin=CODE, end=CODE + len(code) - 1)
    uc.hook_add(UC_HOOK_CODE, service, begin=SERVICE, end=SERVICE + 32)
    try:
        uc.emu_start(CODE, STOP, count=1000)
    except Exception as exc:
        pc = uc.reg_read(arm.UC_ARM64_REG_PC)
        raise RuntimeError(f"Emulation failed at {pc:#x}") from exc
    if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
        raise AssertionError("Callback did not return")
    return {"return": uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, "events": events}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--candidate-buf-offset", type=lambda s: int(s, 0), required=True)
    p.add_argument("--candidate-dev-offset", type=lambda s: int(s, 0), required=True)
    a = p.parse_args()
    stock_sha = hashlib.sha256(a.stock.read_bytes()).hexdigest()
    if stock_sha != STOCK_SHA:
        raise SystemExit("Unexpected stock module")
    old, new = extract(a.stock), extract(a.candidate)
    cases = []
    for flags in (0, 0x1000, 0x400000):
        for size in (0, 0x3fff, 0x4000, 0x4001):
            for valid_prot in (False, True):
                for remap_result in (0, -12, -22):
                    before = run(old, 0x610, 0x320, flags, size, valid_prot, remap_result)
                    after = run(new, a.candidate_buf_offset, a.candidate_dev_offset,
                                flags, size, valid_prot, remap_result)
                    if before != after:
                        raise AssertionError(f"Mismatch: {flags=}, {size=}, {valid_prot=}, {remap_result=}")
                    cases.append({"flags": flags, "size": size, "valid_prot": valid_prot,
                                  "remap_result": remap_result, "match": True})
    result = {"stock_sha256": stock_sha, "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              "cases": cases, "scope": "Valid pointers, mocked page protection, remap and logging. No actual mappings or hardware. Stock ALWAYS_SYSTEM alt_cb_patch_nops was applied in emulation. Other alternatives in this function were verified to be NOP or branch-to-next equivalents."}
    a.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
