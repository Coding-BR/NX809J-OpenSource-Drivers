#!/usr/bin/env python3
"""Compare MHI UCI ioctl, poll and status callbacks with synthetic kernel services."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as a

CASES = ("get", "disabled", "ioctl_ok", "ioctl_error", "poll_disabled", "poll_empty",
         "poll_read", "poll_priority", "poll_write", "poll_all", "status_dtr", "status_other")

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
        file, uci, mhi = 0x210000, 0x211000, 0x212000
        def w64(p, v): uc.mem_write(p, struct.pack("<Q", v))
        def w32(p, v): uc.mem_write(p, struct.pack("<I", v & 0xffffffff))
        def r32(p): return struct.unpack("<I", uc.mem_read(p, 4))[0]
        w64(file + 0x20, uci)
        w64(uci + 0x20, mhi)
        w64(mhi + 0xc0, uci)
        w32(mhi + 0x3d0, 0x35)
        uc.mem_write(uci + 0x154, bytes([case != "disabled" and case != "poll_disabled"]))
        w32(uci + 0x158, 0x12 if case in ("get", "poll_priority", "poll_all") else 0)
        w64(uci + 0xf0, uci + 0xf0)
        w64(uci + 0xf8, uci + 0xf0)
        if case in ("poll_read", "poll_all"):
            w64(uci + 0xf0, uci + 0x500)
        events = []
        def hook(machine, address, _size, _data):
            if address not in calls:
                return
            name = calls[address]
            x = [machine.reg_read(r) for r in (a.UC_ARM64_REG_X0, a.UC_ARM64_REG_X1, a.UC_ARM64_REG_X2)]
            result = 0
            if name == "mhi_device_ioctl":
                events.append([name, x[0] == mhi, x[1], x[2]])
                result = -22 if case == "ioctl_error" else 0
            elif name == "mhi_get_free_desc_count":
                events.append([name, x[0] == mhi, x[1]])
                result = int(case in ("poll_write", "poll_all"))
            elif name in ("mutex_lock", "mutex_unlock"):
                events.append([name, x[0] == uci + 0x30])
            elif name in ("_raw_spin_lock_bh", "_raw_spin_unlock_bh", "_raw_spin_lock_irqsave",
                          "_raw_spin_unlock_irqrestore"):
                events.append([name, x[0] - uci])
                if name == "_raw_spin_lock_irqsave": result = 0x80
            elif name == "__wake_up":
                events.append([name, x[0] - uci, x[1], x[2]])
            else:
                raise ValueError("Unexpected kernel call " + name)
            machine.reg_write(a.UC_ARM64_REG_X0, result & 0xffffffffffffffff)
            machine.reg_write(a.UC_ARM64_REG_PC, address + 4)
        uc.hook_add(UC_HOOK_CODE, hook)
        if case.startswith("status_"):
            fn, args = "mhi_status_cb", (mhi, 9 if case == "status_dtr" else 0)
        elif case.startswith("poll_"):
            fn, args = "mhi_uci_poll", (file, 0)
        else:
            fn, args = "mhi_uci_ioctl", (file, 0x5415 if case == "get" else 0x1234, 0x5678)
        sym = syms.get_symbol_by_name(fn)[0]
        assert sym["st_shndx"] == ti
        for reg, value in zip((a.UC_ARM64_REG_X0, a.UC_ARM64_REG_X1, a.UC_ARM64_REG_X2), args):
            uc.reg_write(reg, value)
        uc.reg_write(a.UC_ARM64_REG_SP, 0x2f0000)
        uc.reg_write(a.UC_ARM64_REG_X30, 0x400000)
        uc.emu_start(base + sym["st_value"], 0x400000, count=10000)
        ret = uc.reg_read(a.UC_ARM64_REG_W0)
        if ret & 0x80000000: ret -= 1 << 32
        return {"return": None if case.startswith("status_") else ret,
                "tiocm": r32(uci + 0x158), "events": events}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    cases = []
    for case in CASES:
        old, new = (exercise(path, case) for path in (args.stock, args.candidate))
        cases.append({"case": case, "match": old == new, "stock": old, "candidate": new})
    expected = [0x12, -515, 0, -22, 8, 0, 0x41, 2, 0x104, 0x147, None, None]
    passed = all(c["match"] and c["stock"]["return"] == e for c, e in zip(cases, expected))
    passed &= cases[2]["stock"]["tiocm"] == 0x35 and cases[3]["stock"]["tiocm"] == 0
    passed &= cases[10]["stock"]["tiocm"] == 0x35 and cases[11]["stock"]["events"] == []
    digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    print(json.dumps({"stock_sha256": digest(args.stock), "candidate_sha256": digest(args.candidate),
                      "match": passed, "case_count": len(cases), "cases": cases}, indent=2))
    if not passed: raise SystemExit(1)

if __name__ == "__main__":
    main()
