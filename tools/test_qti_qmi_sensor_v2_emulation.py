#!/usr/bin/env python3
"""Compare QMI thermal callbacks with synthetic trips and cooling instances."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as a

CASES = ("mode_null", "mode_empty", "mode_enable", "mode_disable", "trend_null",
         "trend_empty", "trend_monitor", "trend_active", "trend_above", "trend_below")

def exercise(path, case):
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
        tz, inst, cdev, trip, out = 0x210000, 0x240000, 0x250000, 0x260000, 0x270000
        def w64(p, v): uc.mem_write(p, struct.pack("<Q", v & 0xffffffffffffffff))
        def w32(p, v): uc.mem_write(p, struct.pack("<I", v & 0xffffffff))
        def r32(p): return struct.unpack("<I", uc.mem_read(p, 4))[0]
        def r64(p): return struct.unpack("<Q", uc.mem_read(p, 8))[0]
        events = []
        is_mode = case.startswith("mode")
        head = tz + 0x5a0 + 0xd0 if is_mode else trip + 0xd0
        node = inst + 0xd0
        w64(head, head)
        w64(head + 8, head)
        if case in ("mode_enable", "mode_disable", "trend_monitor", "trend_active", "trend_above", "trend_below"):
            w64(head, node)
            w64(head + 8, node)
            w64(node, head)
            w64(node + 8, head)
            w64(node - 0xa0, cdev)
            w64(node - 0x98, trip)
            uc.mem_write(node - 0x90, b"\x01")
            w64(node - 0x88, 2)
            w64(node - 0x80, 3 if case == "trend_active" else 2)
            w64(node - 0x78, 7)
            uc.mem_write(cdev + 0x3c8, b"\x01")
        if case != "mode_empty" and is_mode:
            w32(tz + 0x420, 1)
        w32(tz + 0x440, {"trend_above": 101, "trend_below": 80}.get(case, 95))
        w32(trip, 100)
        w32(trip + 4, 10)
        def hook(machine, address, _size, _data):
            if address not in calls:
                return
            name = calls[address]
            if name != "thermal_cdev_update":
                raise ValueError("Unexpected kernel call " + name)
            events.append([name, machine.reg_read(a.UC_ARM64_REG_X0) == cdev])
            machine.reg_write(a.UC_ARM64_REG_PC, address + 4)
        uc.hook_add(UC_HOOK_CODE, hook)
        if is_mode:
            fn = "qti_tz_change_mode"
            args = (0 if case == "mode_null" else tz, 0 if case == "mode_disable" else 1)
        else:
            fn = "qti_tz_get_trend"
            args = (0 if case == "trend_null" else tz, trip, out)
        for reg, value in zip((a.UC_ARM64_REG_X0, a.UC_ARM64_REG_X1, a.UC_ARM64_REG_X2), args):
            uc.reg_write(reg, value)
        uc.reg_write(a.UC_ARM64_REG_SP, 0x2f0000)
        uc.reg_write(a.UC_ARM64_REG_X30, 0x400000)
        sym = syms.get_symbol_by_name(fn)[0]
        uc.emu_start(base + sym["st_value"], 0x400000, count=20000)
        ret = uc.reg_read(a.UC_ARM64_REG_W0)
        if ret & 0x80000000:
            ret -= 1 << 32
        return {"return": ret, "temperature": r32(tz + 0x440), "passive": r32(tz + 0x44c),
                "low": r32(tz + 0x450), "high": r32(tz + 0x454),
                "initialized": bytes(uc.mem_read(node - 0x90, 1)).hex(),
                "target": r64(node - 0x78), "updated": bytes(uc.mem_read(cdev + 0x3c8, 1)).hex(),
                "trend": r32(out), "events": events}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    cases = []
    for case in CASES:
        old, new = (exercise(path, case) for path in (args.stock, args.candidate))
        cases.append({"case": case, "match": old == new, "stock": old, "candidate": new})
    passed = all(c["match"] for c in cases)
    by_name = {c["case"]: c["stock"] for c in cases}
    passed &= by_name["mode_disable"]["events"] == [["thermal_cdev_update", True]]
    passed &= by_name["mode_disable"]["target"] == 0xffffffffffffffff
    passed &= by_name["mode_enable"]["initialized"] == "00" and not by_name["mode_enable"]["events"]
    passed &= by_name["trend_monitor"]["return"] == 0
    passed &= all(by_name[k]["return"] == -22 for k in ("trend_null", "trend_empty", "trend_active", "trend_above", "trend_below"))
    digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    print(json.dumps({"stock_sha256": digest(args.stock), "candidate_sha256": digest(args.candidate),
                      "match": passed, "case_count": len(cases), "cases": cases}, indent=2))
    if not passed:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
