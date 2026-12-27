#!/usr/bin/env python3
"""Compare the governor's registration and callbacks using simulated devfreq."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm

CASES = ("init_ok", "init_error", "exit_ok", "exit_error", "get_freq",
         "event_0", "event_1", "event_2", "event_3", "event_4", "event_5", "event_ffffffff")


def exercise(path, case):
    with path.open("rb") as f:
        elf = ELFFile(f)
        assert elf["e_machine"] == "EM_AARCH64" and elf.little_endian
        syms = elf.get_section_by_name(".symtab")
        ti = elf.get_section_index(".text")
        uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        addresses = {}
        for i, section in enumerate(elf.iter_sections()):
            if section.name not in (".text", ".data", ".rodata", ".rodata.str1.1"):
                continue
            base = 0x10000000 + i * 0x10000
            addresses[i] = base
            uc.mem_map(base, max(4096, (section["sh_size"] + 4095) & ~4095))
            uc.mem_write(base, section.data())
        uc.mem_map(0x14000000, 0x10000)
        uc.mem_map(0x200000, 0x100000)
        calls = {}
        for rs in elf.iter_sections():
            if rs["sh_type"] != "SHT_RELA" or rs["sh_info"] != ti:
                continue
            table = elf.get_section(rs["sh_link"])
            for rel in rs.iter_relocations():
                sym = table.get_symbol(rel["r_info_sym"])
                loc = addresses[ti] + rel["r_offset"]
                kind = rel["r_info_type"]
                word = struct.unpack("<I", uc.mem_read(loc, 4))[0]
                idx = sym["st_shndx"]
                if idx == "SHN_UNDEF":
                    if kind not in (282, 283): raise ValueError("Unexpected external relocation")
                    target = 0x14000000 + len(calls) * 4
                    calls[target] = sym.name
                else:
                    target = addresses[idx] + sym["st_value"] + rel["r_addend"]
                if kind in (282, 283):
                    word = (word & ~0x3ffffff) | (((target - loc) >> 2) & 0x3ffffff)
                elif kind == 275:
                    delta = ((target & ~4095) - (loc & ~4095)) >> 12
                    word = (word & ~0x60ffffe0) | ((delta & 3) << 29) | (((delta >> 2) & 0x7ffff) << 5)
                elif kind == 277:
                    word = (word & ~0x003ffc00) | ((target & 4095) << 10)
                else:
                    raise ValueError(f"Unsupported relocation {kind}")
                uc.mem_write(loc, struct.pack("<I", word))

        def symbol(name):
            sym = syms.get_symbol_by_name(name)[0]
            return addresses[sym["st_shndx"]] + sym["st_value"]
        def string(p):
            out = bytearray()
            for i in range(256):
                c = uc.mem_read(p+i, 1)[0]
                if not c: break
                out.append(c)
            return out.decode(errors="replace")

        governor = symbol("msm_adreno_ro")
        out = 0x220000
        uc.mem_write(out, struct.pack("<Q", 123456789))
        events = []
        def hook(machine, addr, _size, _user):
            if addr not in calls: return
            name = calls[addr]
            x = [machine.reg_read(getattr(arm, f"UC_ARM64_REG_X{i}")) for i in range(3)]
            if name in ("devfreq_add_governor", "devfreq_remove_governor"):
                events.append([name, x[0] == governor, string(x[0]+16)])
                ret = -5 if case.endswith("error") else 0
            elif name == "_printk":
                events.append([name, string(x[0]), string(x[1]), x[2] & 0xffffffff])
                ret = 0
            else:
                raise ValueError("Unexpected call " + name)
            machine.reg_write(arm.UC_ARM64_REG_X0, ret & 0xffffffffffffffff)
            machine.reg_write(arm.UC_ARM64_REG_PC, machine.reg_read(arm.UC_ARM64_REG_X30))
        uc.hook_add(UC_HOOK_CODE, hook)
        if case.startswith("init"):
            fn, args = "msm_adreno_passive_init", ()
        elif case.startswith("exit"):
            fn, args = "msm_adreno_passive_exit", ()
        elif case == "get_freq":
            fn, args = "adreno_passive_get_target_freq", (0, out)
        else:
            fn, args = "adreno_passive_event_handler", (0, int(case[6:], 16), 0)
        for i, value in enumerate(args):
            uc.reg_write(getattr(arm, f"UC_ARM64_REG_X{i}"), value)
        uc.reg_write(arm.UC_ARM64_REG_SP, 0x2f0000)
        uc.reg_write(arm.UC_ARM64_REG_X30, 0x400000)
        uc.emu_start(symbol(fn), 0x400000, count=30000)
        ret = uc.reg_read(arm.UC_ARM64_REG_W0)
        if ret & 0x80000000: ret -= 1 << 32
        return {"return": None if case.startswith("exit") else ret,
                "frequency": struct.unpack("<Q", uc.mem_read(out, 8))[0], "events": events}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", required=True, type=Path)
    p.add_argument("--candidate", required=True, type=Path)
    a = p.parse_args()
    cases = []
    for case in CASES:
        old, new = (exercise(path, case) for path in (a.stock, a.candidate))
        cases.append({"case": case, "match": old == new, "stock": old, "candidate": new})
    passed = all(c["match"] for c in cases)
    by_name = {c["case"]: c["stock"] for c in cases}
    passed &= by_name["init_error"]["return"] == -5
    passed &= by_name["get_freq"]["frequency"] == 123456789
    passed &= all(by_name[c]["return"] == 0 for c in CASES if c.startswith("event"))
    digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    print(json.dumps({"stock_sha256": digest(a.stock), "candidate_sha256": digest(a.candidate),
                      "match": bool(passed), "case_count": len(cases), "cases": cases}, indent=2))
    if not passed: raise SystemExit(1)


if __name__ == "__main__":
    main()
