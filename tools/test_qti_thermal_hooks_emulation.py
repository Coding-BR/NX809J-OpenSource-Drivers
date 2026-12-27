#!/usr/bin/env python3
"""Exercise local thermal hook code with synthetic tracepoint registration."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm


def emulate(path, function, value):
    with path.open("rb") as f:
        elf = ELFFile(f)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64")
        syms = elf.get_section_by_name(".symtab")
        def symbol(name):
            found = syms.get_symbol_by_name(name)
            if not found:
                raise ValueError("Missing " + name)
            return found[0]
        uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        mapped, calls = set(), {}
        base = lambda idx: 0x10000000 + idx * 0x100000
        def map_section(idx):
            if idx in mapped:
                return
            sec = elf.get_section(idx)
            size = max(4096, (sec["sh_size"] + 4095) & ~4095)
            if size > 0x100000:
                raise ValueError("Section too large")
            uc.mem_map(base(idx), size)
            if sec["sh_type"] != "SHT_NOBITS":
                uc.mem_write(base(idx), sec.data())
            mapped.add(idx)
        fn = symbol(function)
        idx = fn["st_shndx"]
        map_section(idx)
        external = {}
        for rels in elf.iter_sections():
            if rels["sh_type"] != "SHT_RELA" or rels["sh_info"] != idx:
                continue
            table = elf.get_section(rels["sh_link"])
            for rel in rels.iter_relocations():
                loc = base(idx) + rel["r_offset"]
                sym = table.get_symbol(rel["r_info_sym"])
                kind, target_idx = rel["r_info_type"], sym["st_shndx"]
                if target_idx == "SHN_UNDEF":
                    if kind in (282, 283):
                        calls[loc] = sym.name
                        continue
                    target = external.setdefault(sym.name, 0x60000000 + len(external) * 0x1000)
                elif isinstance(target_idx, int):
                    map_section(target_idx)
                    target = base(target_idx) + sym["st_value"]
                else:
                    raise ValueError("Unsupported symbol")
                target += rel["r_addend"]
                word = struct.unpack("<I", uc.mem_read(loc, 4))[0]
                if kind == 275:
                    delta = ((target & ~4095) - (loc & ~4095)) >> 12
                    word = (word & ~((3 << 29) | (0x7ffff << 5))) | ((delta & 3) << 29) | (((delta >> 2) & 0x7ffff) << 5)
                elif kind == 277:
                    word = (word & ~(0xfff << 10)) | ((target & 0xfff) << 10)
                else:
                    raise ValueError("Unsupported relocation " + str(kind))
                uc.mem_write(loc, struct.pack("<I", word))
        uc.mem_map(0x200000, 0x10000)
        uc.reg_write(arm.UC_ARM64_REG_SP, 0x20f000)
        uc.reg_write(arm.UC_ARM64_REG_X30, 0x400000)
        uc.reg_write(arm.UC_ARM64_REG_X2, 0x201000)
        uc.mem_write(0x201000, struct.pack("<I", value if function == "qti_thermal_pm_notify" else 0))
        events = []
        def hook(machine, address, _size, _data):
            if address not in calls:
                return
            name = calls[address]
            args = [machine.reg_read(reg) for reg in
                    (arm.UC_ARM64_REG_X0, arm.UC_ARM64_REG_X1, arm.UC_ARM64_REG_X2)]
            if name in ("tracepoint_probe_register", "tracepoint_probe_unregister"):
                cb = symbol("qti_thermal_pm_notify")
                expected = base(cb["st_shndx"]) + cb["st_value"]
                trace = external.get("__tracepoint_android_vh_thermal_pm_notify_suspend")
                events.append((name, args[0] == trace, args[1] == expected, args[2] == 0))
                result = value if name == "tracepoint_probe_register" else 0
            elif name == "_printk":
                events.append((name,))
                result = 0
            else:
                raise ValueError("Unexpected call " + name)
            machine.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)
            machine.reg_write(arm.UC_ARM64_REG_PC, address + 4)
        uc.hook_add(UC_HOOK_CODE, hook)
        uc.emu_start(base(idx) + fn["st_value"], 0x400000, count=2000)
        return {"return": uc.reg_read(arm.UC_ARM64_REG_W0),
                "value": struct.unpack("<I", uc.mem_read(0x201000, 4))[0], "events": events}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    cases = [("qti_thermal_pm_notify", n) for n in (0, 1, 0xffffffff)]
    cases += [("init_module", 0), ("init_module", -12), ("cleanup_module", 0)]
    results = []
    for name, value in cases:
        old, new = (emulate(path, name, value) for path in (a.stock, a.candidate))
        results.append({"function": name, "input": value, "match": old == new, "stock": old, "candidate": new})
    digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    def expected(case):
        name, value = case["function"], case["input"]
        if name == "qti_thermal_pm_notify":
            return {"return": 0, "value": 1, "events": []}
        operation = "tracepoint_probe_register" if name == "init_module" else "tracepoint_probe_unregister"
        events = [(operation, True, True, True)]
        if name == "init_module" and value:
            events.append(("_printk",))
        return {"return": 0, "value": 0, "events": events}
    passed = all(x["match"] and x["stock"] == expected(x) for x in results)
    print(json.dumps({"stock_sha256": digest(a.stock), "candidate_sha256": digest(a.candidate),
                      "match": passed, "cases": results}, indent=2))
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
