#!/usr/bin/env python3
"""Compare QMI cooling state callbacks with a simulated request transport."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as a

CASES = ("max", "current", "max_null", "current_null", "set_null", "set_over_limit",
         "set_same", "set_disconnected", "set_success", "set_failure", "set_zero")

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
        def symbol(name):
            sym = syms.get_symbol_by_name(name)[0]
            assert sym["st_shndx"] == ti
            return base + sym["st_value"]
        send = symbol("qmi_tmd_send_state_request")
        uc.mem_map(0x200000, 0x100000)
        dev, data, out = 0x210000, 0x211000, 0x212000
        def w64(p, v): uc.mem_write(p, struct.pack("<Q", v))
        def w32(p, v): uc.mem_write(p, struct.pack("<I", v))
        def r32(p): return struct.unpack("<I", uc.mem_read(p, 4))[0]
        def r64(p): return struct.unpack("<Q", uc.mem_read(p, 8))[0]
        null = case.endswith("_null")
        w64(dev + 0x3b0, 0 if null else data)
        w32(data + 0x68, 2)
        w32(data + 0x6c, 5)
        uc.mem_write(data + 0x48, bytes([case in ("set_success", "set_failure", "set_zero")]))
        events = []
        def hook(machine, address, _size, _user):
            if address != send:
                return
            x0 = machine.reg_read(a.UC_ARM64_REG_X0)
            x1 = machine.reg_read(a.UC_ARM64_REG_X1)
            events.append(["send_state", x0 == data, x1 & 0xff])
            machine.reg_write(a.UC_ARM64_REG_X0, (-5 if case == "set_failure" else 0) & 0xffffffffffffffff)
            machine.reg_write(a.UC_ARM64_REG_PC, machine.reg_read(a.UC_ARM64_REG_X30))
        uc.hook_add(UC_HOOK_CODE, hook)
        if case.startswith("max"):
            fn, arg = "qmi_get_max_state", out
        elif case.startswith("current"):
            fn, arg = "qmi_get_cur_state", out
        else:
            fn = "qmi_set_cur_state"
            arg = 6 if case == "set_over_limit" else 2 if case == "set_same" else 0 if case == "set_zero" else 3
        uc.reg_write(a.UC_ARM64_REG_X0, dev)
        uc.reg_write(a.UC_ARM64_REG_X1, arg)
        uc.reg_write(a.UC_ARM64_REG_SP, 0x2f0000)
        uc.reg_write(a.UC_ARM64_REG_X30, 0x400000)
        uc.emu_start(symbol(fn), 0x400000, count=10000)
        ret = uc.reg_read(a.UC_ARM64_REG_W0)
        if ret & 0x80000000: ret -= 1 << 32
        return {"return": ret, "state": r32(data + 0x68), "output": r64(out), "events": events}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    cases = []
    for case in CASES:
        old, new = (exercise(path, case) for path in (args.stock, args.candidate))
        cases.append({"case": case, "match": old == new, "stock": old, "candidate": new})
    expected = [(0, 2, 5), (0, 2, 2), (-22, 2, 0), (-22, 2, 0), (-22, 2, 0),
                (-22, 2, 0), (0, 2, 0), (0, 3, 0), (0, 3, 0), (-5, 3, 0), (0, 0, 0)]
    passed = all(c["match"] and tuple(c["stock"][k] for k in ("return", "state", "output")) == e
                 for c, e in zip(cases, expected))
    passed &= cases[8]["stock"]["events"] == [["send_state", True, 3]]
    passed &= cases[9]["stock"]["events"] == [["send_state", True, 3]]
    passed &= cases[10]["stock"]["events"] == [["send_state", True, 0]]
    digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    print(json.dumps({"stock_sha256": digest(args.stock), "candidate_sha256": digest(args.candidate),
                      "match": passed, "case_count": len(cases), "cases": cases}, indent=2))
    if not passed: raise SystemExit(1)

if __name__ == "__main__":
    main()
