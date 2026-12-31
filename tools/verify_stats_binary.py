#!/usr/bin/env python3
"""Compare local ARM64 ELF functions and emulate zte_parse with modeled kernel helpers."""
import argparse
import difflib
import json
import random
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm64_const import (UC_ARM64_REG_X0, UC_ARM64_REG_X1,
                                 UC_ARM64_REG_X2, UC_ARM64_REG_X22,
                                 UC_ARM64_REG_SP, UC_ARM64_REG_LR,
                                 UC_ARM64_REG_PC)
import unicorn.arm64_const as regs

NAMES = ("__zte_lock_task_sighand", "init_module", "zte_add_del_listener",
         "zte_cgroupstats_user_cmd", "zte_mk_reply", "zte_parse",
         "zte_prepare_reply", "zte_taskstats_user_cmd")
CODE, STUB, GLOBAL, TASK, ATTR, MASK, HEAP, STACK = (
    0x100000, 0x300000, 0x400000, 0x402000, 0x410000, 0x430000,
    0x500000, 0x600000)
STOP = STUB + 0xf000
HELPERS = ("__kmalloc_noprof", "nla_strscpy", "bitmap_parselist", "kfree")


def read_elf(path):
    with open(path, "rb") as f:
        elf = ELFFile(f)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64 ELF")
        symtab = elf.get_section_by_name(".symtab")
        result = {}
        for sym in symtab.iter_symbols():
            if sym.name not in NAMES or not isinstance(sym["st_shndx"], int):
                continue
            sec = elf.get_section(sym["st_shndx"])
            start, size = sym["st_value"], sym["st_size"]
            relsec = elf.get_section_by_name(".rela" + sec.name)
            relocs = []
            if relsec:
                for r in relsec.iter_relocations():
                    if start <= r["r_offset"] < start + size:
                        target = symtab.get_symbol(r["r_info_sym"])
                        name = target.name
                        if not name and isinstance(target["st_shndx"], int):
                            name = elf.get_section(target["st_shndx"]).name
                        relocs.append((r["r_offset"] - start, r["r_info_type"],
                                       name, r["r_addend"]))
            result[sym.name] = (sec.data()[start:start + size], sorted(relocs))
        if set(result) != set(NAMES):
            raise ValueError("Missing expected function symbols")
        return result


def signed32(value):
    return value - (1 << 32) if value & (1 << 31) else value


def normalized_calls(path, functions):
    """Resolve direct calls to named functions in the same ELF section."""
    with open(path, "rb") as f:
        elf = ELFFile(f)
        symbols = {s.name: (s["st_shndx"], s["st_value"])
                   for s in elf.get_section_by_name(".symtab").iter_symbols()
                   if s.name in NAMES and isinstance(s["st_shndx"], int)}
    targets = {location: name for name, location in symbols.items()}
    result = {}
    for name, (code, _) in functions.items():
        section, start = symbols[name]
        words = []
        for offset in range(0, len(code), 4):
            word = int.from_bytes(code[offset:offset + 4], "little")
            target = None
            if word & 0xfc000000 == 0x94000000:
                imm = word & 0x3ffffff
                if imm & (1 << 25):
                    imm -= 1 << 26
                target = targets.get((section, start + offset + imm * 4))
            words.append(("call", target) if target else ("word", word))
        result[name] = words
    return result


def parse_list(text, nbits):
    if not text:
        return 0, 0
    bits = 0
    try:
        for item in text.split(","):
            bounds = item.split("-")
            if len(bounds) == 1:
                lo = hi = int(bounds[0])
            elif len(bounds) == 2:
                lo, hi = map(int, bounds)
            else:
                return -22, 0
            if lo < 0 or hi < lo:
                return -22, 0
            if hi >= nbits:
                return -34, 0
            for bit in range(lo, hi + 1):
                bits |= 1 << bit
    except ValueError:
        return -22, 0
    return 0, bits


def emulate(function, data, nbits, fail_alloc=False, fail_bitmap=False, guard=False):
    code, relocs = function
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for addr, size in ((CODE, 0x10000), (STUB, 0x10000), (GLOBAL, 0x10000),
                       (ATTR, 0x20000), (MASK, 0x10000),
                       (HEAP, 0x20000), (STACK, 0x100000)):
        uc.mem_map(addr, size)
    uc.mem_write(CODE, code)
    uc.mem_write(GLOBAL, struct.pack("<I", nbits))
    uc.mem_write(MASK, bytes(8) + (b"\xa5" * 64 if guard else bytes(64)))
    if data is not None:
        length, payload = data
        uc.mem_write(ATTR, struct.pack("<HH", length, 0) + payload)
    helper_addr = {name: STUB + i * 0x100 for i, name in enumerate(HELPERS)}
    for offset, kind, name, addend in relocs:
        if name in helper_addr:
            target = helper_addr[name]
        elif name == "nr_cpu_ids":
            target = GLOBAL
        elif name == ".codetag.alloc_tags":
            target = TASK + 0x100
        else:
            raise ValueError("Unexpected parse relocation " + name)
        target += addend
        pc = CODE + offset
        ins = struct.unpack("<I", uc.mem_read(pc, 4))[0]
        if kind == 283:
            ins = (ins & 0xfc000000) | (((target - pc) >> 2) & 0x3ffffff)
        elif kind == 275:
            delta = ((target & ~4095) - (pc & ~4095)) >> 12
            ins = (ins & ~0x60ffffe0) | ((delta & 3) << 29) | (((delta >> 2) & 0x7ffff) << 5)
        elif kind == 277:
            ins = (ins & ~0x3ffc00) | ((target & 4095) << 10)
        elif kind == 285:
            ins = (ins & ~0x3ffc00) | (((target & 4095) >> 2) << 10)
        else:
            raise ValueError("Unsupported relocation " + str(kind))
        uc.mem_write(pc, struct.pack("<I", ins))
    calls = []
    allocations = 0

    def hook(machine, address, size, _):
        nonlocal allocations
        if address in helper_addr.values():
            name = next(k for k, v in helper_addr.items() if v == address)
            x0 = machine.reg_read(UC_ARM64_REG_X0)
            x1 = machine.reg_read(UC_ARM64_REG_X1)
            x2 = machine.reg_read(UC_ARM64_REG_X2)
            calls.append(name)
            if name == "__kmalloc_noprof":
                allocations += 1
                value = 0 if fail_alloc or (fail_bitmap and allocations == 2) else (
                    HEAP if allocations == 1 else HEAP + 0x10000)
            elif name == "nla_strscpy":
                raw = bytes(machine.mem_read(x1 + 4, max(0, x2 - 1)))
                raw = raw.split(b"\0", 1)[0] + b"\0"
                machine.mem_write(x0, raw)
                value = len(raw) - 1
            elif name == "bitmap_parselist":
                raw = bytes(machine.mem_read(x0, 512)).split(b"\0", 1)[0]
                value, bits = parse_list(raw.decode("ascii", errors="replace"), x2)
                machine.mem_write(x1, bits.to_bytes((x2 + 63) // 64 * 8, "little"))
            else:
                value = 0
            machine.reg_write(UC_ARM64_REG_X0, value & 0xffffffffffffffff)
            machine.reg_write(UC_ARM64_REG_PC, machine.reg_read(UC_ARM64_REG_LR))
            return
        ins = struct.unpack("<I", machine.mem_read(address, 4))[0]
        if (ins & 0xffffffe0) == 0xd5384100:
            reg = getattr(regs, "UC_ARM64_REG_X" + str(ins & 31))
            machine.reg_write(reg, TASK)
            machine.reg_write(UC_ARM64_REG_PC, address + 4)
        elif ins in (0xd503233f, 0xd50323bf):
            machine.reg_write(UC_ARM64_REG_PC, address + 4)

    uc.hook_add(UC_HOOK_CODE, hook)
    uc.reg_write(UC_ARM64_REG_SP, STACK + 0xff000)
    uc.reg_write(UC_ARM64_REG_LR, STOP)
    uc.reg_write(UC_ARM64_REG_X0, ATTR if data is not None else 0)
    uc.reg_write(UC_ARM64_REG_X1, MASK)
    uc.emu_start(CODE, STOP, count=3000)
    if uc.reg_read(UC_ARM64_REG_PC) != STOP:
        raise ValueError("Emulation did not return")
    result = signed32(uc.reg_read(UC_ARM64_REG_X0) & 0xffffffff)
    if guard and bytes(uc.mem_read(MASK + 8, 64)) != b"\xa5" * 64:
        raise ValueError("Parser wrote beyond the caller's single word")
    return result, bytes(uc.mem_read(MASK, 8)).hex(), calls


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--stock", required=True)
    ap.add_argument("--candidate", required=True)
    ap.add_argument("--cases", type=int, default=300)
    args = ap.parse_args()
    a, b = read_elf(args.stock), read_elf(args.candidate)
    an, bn = normalized_calls(args.stock, a), normalized_calls(args.candidate, b)
    static = {}
    for name in NAMES:
        x, xr = a[name]
        y, yr = b[name]
        words = lambda v: [v[i:i+4] for i in range(0, len(v), 4)]
        matches = sum(z.size for z in difflib.SequenceMatcher(
            None, words(x), words(y), autojunk=False).get_matching_blocks())
        static[name] = {"stock_instructions": len(x)//4,
                        "candidate_instructions": len(y)//4,
                        "raw_instruction_matches": matches,
                        "named_call_normalized_matches": sum(z.size for z in
                            difflib.SequenceMatcher(None, an[name], bn[name],
                                                    autojunk=False).get_matching_blocks()),
                        "identical_bytes": x == y,
                        "identical_relocation_records": xr == yr}
    rng = random.Random(809)
    texts = [b"", b"0", b"0-7", b"2,4", b"bad", b"7-2", b"8",
             b"0" * 287, b"0" * 288, b"0" * 289]
    for _ in range(args.cases):
        lo, hi = sorted((rng.randrange(12), rng.randrange(12)))
        texts.append(rng.choice([str(lo), f"{lo}-{hi}", f"{lo},{hi}", "invalid"]).encode())
    cases = [(None, False)]
    for text in texts:
        payload = text + b"\0"
        for fail in (False, True):
            cases.append(((len(payload) + 4, payload), fail))
    for size in (0, 1, 3, 4, 5, 296, 297, 65535):
        cases.append(((size, b"0\0"), False))
    for i, (data, fail) in enumerate(cases):
        left = emulate(a["zte_parse"], data, 8, fail)
        right = emulate(b["zte_parse"], data, 8, fail)
        if left != right:
            raise SystemExit(f"Mismatch case {i}: {left} != {right}")
    # Report the index-32 behavior for the supplied candidate and stock.
    wide = (7, b"32\0")
    old = emulate(a["zte_parse"], wide, 64)
    new = emulate(b["zte_parse"], wide, 64)
    print(json.dumps({"static": static, "parse_cases_passed": len(cases),
                      "cpu_count_tested": 8,
                      "index_32_result_at_64_cpus": {"stock": old[0], "candidate": new[0]},
                      "limitations": ["Modeled kernel helpers, not a running kernel",
                                      "Static byte matches exclude relocation target semantics",
                                      "Only zte_parse is emulated"]}, indent=2))


if __name__ == "__main__":
    main()
