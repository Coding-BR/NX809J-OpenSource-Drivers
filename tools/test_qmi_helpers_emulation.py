#!/usr/bin/env python3
"""Compare QMI decoding with synthetic AArch64 memory and kernel calls."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as a

CASES = {
    "byte": ([(3, 1, 1, 0, 1, 0)], bytes.fromhex("0101002a"), 4, "2a"),
    "word": ([(4, 1, 2, 0, 1, 0)], bytes.fromhex("0102003412"), 5, "3412"),
    "dword": ([(5, 1, 4, 0, 1, 0)], bytes.fromhex("01040078563412"), 7, "78563412"),
    "array": ([(3, 3, 1, 1, 1, 0)], bytes.fromhex("010300010203"), 6, "010203"),
    "optional": ([(1, 1, 1, 0, 16, 0), (3, 1, 1, 0, 16, 1)],
                 bytes.fromhex("10010055"), 4, "0155"),
    "unknown_optional": ([(3, 1, 1, 0, 1, 0)], bytes.fromhex("10010055"), 4, "00"),
    "unknown_required": ([(3, 1, 1, 0, 1, 0)], bytes.fromhex("02010055"), -22, "00"),
    "truncated_header": ([(3, 1, 1, 0, 1, 0)], bytes.fromhex("0101"), -22, "00"),
}

def exercise(path, case):
    schema, wire, _, expected = CASES[case]
    with path.open("rb") as f:
        elf = ELFFile(f)
        assert elf["e_machine"] == "EM_AARCH64" and elf.little_endian
        ti = elf.get_section_index(".text")
        sec = elf.get_section(ti)
        syms = elf.get_section_by_name(".symtab")
        uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        base = 0x10000000
        uc.mem_map(base, (sec["sh_size"] + 4095) & ~4095)
        uc.mem_write(base, sec.data())
        calls = {}
        for rs in elf.iter_sections():
            if rs["sh_type"] != "SHT_RELA" or rs["sh_info"] != ti:
                continue
            table = elf.get_section(rs["sh_link"])
            for rel in rs.iter_relocations():
                sym = table.get_symbol(rel["r_info_sym"])
                loc, kind = base + rel["r_offset"], rel["r_info_type"]
                if kind not in (282, 283):
                    continue
                if sym["st_shndx"] == "SHN_UNDEF":
                    calls[loc] = sym.name
                elif sym["st_shndx"] == ti:
                    word = struct.unpack("<I", uc.mem_read(loc, 4))[0]
                    delta = sym["st_value"] + rel["r_addend"] - rel["r_offset"]
                    uc.mem_write(loc, struct.pack("<I", (word & ~0x3ffffff) | ((delta >> 2) & 0x3ffffff)))
        uc.mem_map(0x200000, 0x100000)
        ei, out, src = 0x210000, 0x211000, 0x212000
        for i, (kind, length, size, array, tlv, offset) in enumerate(schema):
            uc.mem_write(ei + i * 32, struct.pack("<IIIIB3xI8x", kind, length, size, array, tlv, offset))
        uc.mem_write(src, wire)
        events = []
        def hook(machine, address, _size, _data):
            word = struct.unpack("<I", machine.mem_read(address, 4))[0]
            if word & ~31 == 0xd5384100:
                reg = getattr(a, "UC_ARM64_REG_X" + str(word & 31))
                machine.reg_write(reg, 0x280000)
                machine.reg_write(a.UC_ARM64_REG_PC, address + 4)
                return
            if address not in calls:
                return
            name = calls[address]
            x0, x1, x2 = [machine.reg_read(r) for r in
                          (a.UC_ARM64_REG_X0, a.UC_ARM64_REG_X1, a.UC_ARM64_REG_X2)]
            if name == "memcpy":
                machine.mem_write(x0, bytes(machine.mem_read(x1, x2)))
                result = x0
            elif name == "_printk":
                events.append(name)
                result = 0
            else:
                raise ValueError("Unexpected kernel call " + name)
            machine.reg_write(a.UC_ARM64_REG_X0, result)
            machine.reg_write(a.UC_ARM64_REG_PC, address + 4)
        uc.hook_add(UC_HOOK_CODE, hook)
        sym = syms.get_symbol_by_name("qmi_decode")[0]
        for reg, value in zip((a.UC_ARM64_REG_X0, a.UC_ARM64_REG_X1, a.UC_ARM64_REG_X2,
                               a.UC_ARM64_REG_X3, a.UC_ARM64_REG_X4), (ei, out, src, len(wire), 1)):
            uc.reg_write(reg, value)
        uc.reg_write(a.UC_ARM64_REG_SP, 0x2f0000)
        uc.reg_write(a.UC_ARM64_REG_X30, 0x400000)
        uc.emu_start(base + sym["st_value"], 0x400000, count=100000)
        ret = uc.reg_read(a.UC_ARM64_REG_W0)
        if ret & 0x80000000:
            ret -= 1 << 32
        return {"return": ret, "output": bytes(uc.mem_read(out, len(bytes.fromhex(expected)))).hex(),
                "events": events}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    cases = []
    for case, (_, _, expected_ret, expected_out) in CASES.items():
        old, new = (exercise(path, case) for path in (args.stock, args.candidate))
        passed = old == new and old["return"] == expected_ret and old["output"] == expected_out
        cases.append({"case": case, "match": passed, "stock": old, "candidate": new})
    digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    passed = all(c["match"] for c in cases)
    print(json.dumps({"stock_sha256": digest(args.stock), "candidate_sha256": digest(args.candidate),
                      "match": passed, "case_count": len(cases), "cases": cases}, indent=2))
    if not passed:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
