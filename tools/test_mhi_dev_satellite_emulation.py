#!/usr/bin/env python3
"""Compare MHI satellite fatal-status callbacks with synthetic kernel services."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as a

CASES = ("ordinary", "ordinary_no_device", "fatal_ready", "fatal_running",
         "fatal_disconnected", "fatal_already_detected", "fatal_error")

def exercise(path, case):
    with path.open("rb") as f:
        elf = ELFFile(f)
        assert elf["e_machine"] == "EM_AARCH64" and elf.little_endian
        ti = elf.get_section_index(".text")
        sec = elf.get_section(ti)
        syms = elf.get_section_by_name(".symtab")
        uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        base, global_page = 0x10000000, 0x11000000
        uc.mem_map(base, (sec["sh_size"] + 4095) & ~4095)
        uc.mem_write(base, sec.data())
        uc.mem_map(global_page, 4096)
        uc.mem_write(global_page, struct.pack("<Q", 0x1234))
        calls = {}
        for rs in elf.iter_sections():
            if rs["sh_type"] != "SHT_RELA" or rs["sh_info"] != ti:
                continue
            table = elf.get_section(rs["sh_link"])
            for rel in rs.iter_relocations():
                sym = table.get_symbol(rel["r_info_sym"])
                loc, kind = base + rel["r_offset"], rel["r_info_type"]
                if kind == 283 and sym["st_shndx"] == "SHN_UNDEF":
                    calls[loc] = sym.name
                if sym.name != "system_wq":
                    continue
                word = struct.unpack("<I", uc.mem_read(loc, 4))[0]
                if kind == 275:
                    delta = (global_page >> 12) - (loc >> 12)
                    word = (word & ~((3 << 29) | (0x7ffff << 5))) | ((delta & 3) << 29) | (((delta >> 2) & 0x7ffff) << 5)
                elif kind == 286:
                    word &= ~(0xfff << 10)
                else:
                    raise ValueError("Unexpected system_wq relocation")
                uc.mem_write(loc, struct.pack("<I", word))
        uc.mem_map(0x200000, 0x100000)
        dev, sat_dev, cntrl = 0x210000, 0x211000, 0x212000
        def w64(addr, val): uc.mem_write(addr, struct.pack("<Q", val))
        def w32(addr, val): uc.mem_write(addr, struct.pack("<I", val))
        def r32(addr): return struct.unpack("<I", uc.mem_read(addr, 4))[0]
        if case != "ordinary_no_device":
            w64(dev + 0xc0, sat_dev)
        w64(sat_dev + 0x18, cntrl)
        state = {"fatal_running": 1, "fatal_disconnected": 2,
                 "fatal_already_detected": 3, "fatal_error": 4}.get(case, 0)
        w32(cntrl + 0x104, state)
        events = []
        def hook(machine, address, _size, _data):
            if address not in calls:
                return
            name = calls[address]
            x0, x1, x2 = [machine.reg_read(r) for r in
                          (a.UC_ARM64_REG_X0, a.UC_ARM64_REG_X1, a.UC_ARM64_REG_X2)]
            if name == "_raw_spin_lock_irqsave":
                events.append([name, x0 - cntrl])
                result = 0x80
            elif name == "_raw_spin_unlock_irqrestore":
                events.append([name, x0 - cntrl, x1])
                result = 0
            elif name == "queue_work_on":
                events.append([name, x0, x1 == 0x1234, x2 - cntrl])
                result = 1
            else:
                raise ValueError("Unexpected kernel call " + name)
            machine.reg_write(a.UC_ARM64_REG_X0, result)
            machine.reg_write(a.UC_ARM64_REG_PC, address + 4)
        uc.hook_add(UC_HOOK_CODE, hook)
        sym = syms.get_symbol_by_name("mhi_sat_dev_status_cb")[0]
        uc.reg_write(a.UC_ARM64_REG_X0, dev)
        uc.reg_write(a.UC_ARM64_REG_X1, 0 if case.startswith("ordinary") else 7)
        uc.reg_write(a.UC_ARM64_REG_SP, 0x2f0000)
        uc.reg_write(a.UC_ARM64_REG_X30, 0x400000)
        uc.emu_start(base + sym["st_value"], 0x400000, count=10000)
        return {"state": r32(cntrl + 0x104), "events": events}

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
    passed &= [c["stock"]["state"] for c in cases] == [0, 0, 0, 3, 2, 3, 4]
    passed &= all(not c["stock"]["events"] for c in cases[:2])
    passed &= ["queue_work_on", 32, True, 0xc8] in cases[3]["stock"]["events"]
    passed &= all(not any(e[0] == "queue_work_on" for e in c["stock"]["events"])
                  for c in (cases[2], cases[4], cases[5], cases[6]))
    digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    print(json.dumps({"stock_sha256": digest(args.stock), "candidate_sha256": digest(args.candidate),
                      "match": passed, "case_count": len(cases), "cases": cases}, indent=2))
    if not passed:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
