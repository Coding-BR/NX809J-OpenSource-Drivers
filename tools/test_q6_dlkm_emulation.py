#!/usr/bin/env python3
"""Compare audio notifier wrappers using simulated kernel notifier chains."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm

FUNCTIONS = ("msm_aud_evt_register_client", "msm_aud_evt_unregister_client",
             "msm_aud_evt_notifier_call_chain", "msm_aud_evt_blocking_register_client",
             "msm_aud_evt_blocking_unregister_client", "msm_aud_evt_blocking_notifier_call_chain")
CASES = tuple((fn, ret) for fn in FUNCTIONS for ret in (0, -22))


def exercise(path, case):
    with path.open("rb") as f:
        elf = ELFFile(f)
        assert elf["e_machine"] == "EM_AARCH64" and elf.little_endian
        syms = elf.get_section_by_name(".symtab")
        ti = elf.get_section_index(".text")
        uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        addresses = {}
        for i, section in enumerate(elf.iter_sections()):
            if section.name not in (".text", ".data", ".bss", ".rodata", ".rodata.str1.1"):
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

        fn, expected_return = case
        atomic = symbol("msm_aud_evt_notifier_list")
        blocking = symbol("msm_aud_evt_blocking_notifier_list")
        events = []
        def hook(machine, addr, _size, _user):
            if addr not in calls: return
            name = calls[addr]
            x = [machine.reg_read(getattr(arm, f"UC_ARM64_REG_X{i}")) for i in range(3)]
            if name not in ("atomic_notifier_chain_register", "atomic_notifier_chain_unregister",
                            "atomic_notifier_call_chain", "blocking_notifier_chain_register",
                            "blocking_notifier_chain_unregister", "blocking_notifier_call_chain"):
                raise ValueError("Unexpected call " + name)
            chain = "atomic" if x[0] == atomic else "blocking" if x[0] == blocking else "unknown"
            events.append([name, chain, x[1]] + ([x[2]] if name.endswith("call_chain") else []))
            machine.reg_write(arm.UC_ARM64_REG_X0, expected_return & 0xffffffffffffffff)
            machine.reg_write(arm.UC_ARM64_REG_PC, machine.reg_read(arm.UC_ARM64_REG_X30))
        uc.hook_add(UC_HOOK_CODE, hook)
        args = (0x1234, 0x230000) if fn.endswith("call_chain") else (0x230000,)
        for i, value in enumerate(args):
            uc.reg_write(getattr(arm, f"UC_ARM64_REG_X{i}"), value)
        uc.reg_write(arm.UC_ARM64_REG_SP, 0x2f0000)
        uc.reg_write(arm.UC_ARM64_REG_X30, 0x400000)
        uc.emu_start(symbol(fn), 0x400000, count=30000)
        ret = uc.reg_read(arm.UC_ARM64_REG_W0)
        if ret & 0x80000000: ret -= 1 << 32
        return {"return": ret, "events": events}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", required=True, type=Path)
    p.add_argument("--candidate", required=True, type=Path)
    a = p.parse_args()
    cases = []
    for case in CASES:
        old, new = (exercise(path, case) for path in (a.stock, a.candidate))
        cases.append({"case": list(case), "match": old == new, "stock": old, "candidate": new})
    passed = all(c["match"] for c in cases)
    passed &= all(c["stock"]["return"] == c["case"][1] and len(c["stock"]["events"]) == 1
                  and c["stock"]["events"][0][1] != "unknown" for c in cases)
    digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    print(json.dumps({"stock_sha256": digest(a.stock), "candidate_sha256": digest(a.candidate),
                      "match": bool(passed), "case_count": len(cases), "cases": cases}, indent=2))
    if not passed: raise SystemExit(1)


if __name__ == "__main__":
    main()
