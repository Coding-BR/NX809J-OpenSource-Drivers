#!/usr/bin/env python3
"""Compare voltage adjustment callbacks with simulated regmap services."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm

CASES = ("get_valid", "get_disabled", "get_read_error", "get_null_global", "get_null_cpu",
         "set_zero", "set_max", "set_invalid_global", "set_invalid_cpu", "set_write_error",
         "debug_set", "debug_set_error", "show", "probe_ok", "probe_alloc_fail",
         "probe_no_regmap", "remove")
SWEEP = tuple(f"get_val_{v:02x}" for v in range(256)) + tuple(
    f"set_pair_{g}_{c}" for g in range(8) for c in range(8)) + tuple(
    f"debug_set_val_{v:x}" for v in (0, 7, 8, 0x70, 0x77, 0x80, 0x88, 0xff, 0x100,
                                    0xffffffff, 1 << 63, (1 << 64) - 1))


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
            if section["sh_type"] != "SHT_NOBITS":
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
                    if kind not in (282, 283):
                        raise ValueError("Unexpected external relocation")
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
                elif kind == 286:
                    word = (word & ~0x003ffc00) | (((target & 4095) >> 3) << 10)
                else:
                    raise ValueError(f"Unsupported relocation {kind}")
                uc.mem_write(loc, struct.pack("<I", word))

        data, regmap, root, dev = 0x220000, 0x230000, 0x240000, 0x250010
        task, out1, out2 = 0x260000, 0x270000, 0x270010
        def w64(p, v): uc.mem_write(p, struct.pack("<Q", v))
        def r64(p): return struct.unpack("<Q", uc.mem_read(p, 8))[0]
        def byte(p): return uc.mem_read(p, 1)[0]
        def string(p):
            result = bytearray()
            for i in range(256):
                c = uc.mem_read(p + i, 1)[0]
                if not c:
                    break
                result.append(c)
            return result.decode(errors="replace")
        def symbol(name):
            sym = syms.get_symbol_by_name(name)[0]
            return addresses[sym["st_shndx"]] + sym["st_value"]

        # A probe must establish its own links in zeroed memory.
        if not case.startswith("probe"):
            w64(symbol("pd"), data)
            w64(data + 0x30, regmap)
            w64(data + 0x38, root)
            w64(dev + 0x98, data)
        w64(task + 0x710, 0x12345678)
        uc.mem_write(out1, b"\xaa")
        uc.mem_write(out2, b"\xbb")
        events = []
        regs = (arm.UC_ARM64_REG_X0, arm.UC_ARM64_REG_X1, arm.UC_ARM64_REG_X2)

        def hook(machine, addr, _size, _user):
            word = struct.unpack("<I", machine.mem_read(addr, 4))[0]
            if word & 0xffffffe0 == 0xd5384100:
                machine.reg_write(getattr(arm, "UC_ARM64_REG_X" + str(word & 31)), task)
                machine.reg_write(arm.UC_ARM64_REG_PC, addr + 4)
                return
            if addr not in calls:
                return
            name = calls[addr]
            x = [machine.reg_read(reg) for reg in regs]
            result = 0
            if name in ("mutex_lock", "mutex_unlock"):
                events.append([name])
            elif name == "regmap_read":
                events.append([name, x[0] == regmap, x[1]])
                if case == "get_read_error":
                    result = -5
                else:
                    value = (int(case.removeprefix("get_val_"), 16) if case.startswith("get_val_")
                             else 0x25 if case == "get_disabled" else 0xbd)
                    machine.mem_write(x[2], struct.pack("<I", value))
            elif name == "regmap_write":
                events.append([name, x[0] == regmap, x[1], x[2] & 0xffffffff])
                result = -5 if case in ("set_write_error", "debug_set_error") else 0
            elif name == "_printk":
                events.append([name, string(x[0])])
            elif name == "seq_printf":
                events.append([name, string(x[1]), x[2] & 0xffffffff])
            elif name == "devm_kmalloc":
                events.append([name, x[1], x[2]])
                result = 0 if case == "probe_alloc_fail" else data
            elif name == "dev_get_regmap":
                events.append([name])
                result = 0 if case == "probe_no_regmap" else regmap
            elif name == "debugfs_create_dir":
                events.append([name, string(x[0])])
                result = root
            elif name == "debugfs_create_file":
                events.append([name, string(x[0]), x[1], x[2] == root])
                result = root + 0x100
            elif name == "__mutex_init":
                events.append([name, string(x[1])])
            elif name == "debugfs_remove":
                events.append([name, x[0] == root])
            else:
                raise ValueError("Unexpected kernel call " + name)
            machine.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)
            machine.reg_write(arm.UC_ARM64_REG_PC, machine.reg_read(arm.UC_ARM64_REG_X30))

        uc.hook_add(UC_HOOK_CODE, hook)
        if case.startswith("get_"):
            fn = "qvadj_get_cur_voltage_overrides"
            args = (0 if case == "get_null_global" else out1, 0 if case == "get_null_cpu" else out2)
        elif case.startswith("set_"):
            fn = "qvadj_set_next_voltage_overrides"
            args = (tuple(map(int, case.removeprefix("set_pair_").split("_")))
                    if case.startswith("set_pair_") else
                    {"set_zero": (0, 0), "set_max": (7, 7), "set_invalid_global": (8, 0),
                     "set_invalid_cpu": (0, 255), "set_write_error": (2, 3)}[case])
        elif case.startswith("debug_set"):
            value = (int(case.removeprefix("debug_set_val_"), 16)
                     if case.startswith("debug_set_val_") else 0x123)
            fn, args = "qvadj_set_overrides", (0, value)
        elif case == "show":
            fn, args = "qvadj_get_overrides_show", (0x280000, 0)
        elif case.startswith("probe"):
            fn, args = "qvadj_probe", (dev - 0x10,)
        else:
            fn, args = "qvadj_remove", (dev - 0x10,)
        for reg, value in zip(regs, args):
            uc.reg_write(reg, value)
        uc.reg_write(arm.UC_ARM64_REG_SP, 0x2f0000)
        uc.reg_write(arm.UC_ARM64_REG_X30, 0x400000)
        uc.emu_start(symbol(fn), 0x400000, count=30000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != 0x400000:
            raise ValueError(f"{case} did not return")
        result = uc.reg_read(arm.UC_ARM64_REG_W0)
        if result & 0x80000000:
            result -= 1 << 32
        return {"return": None if case == "remove" else result, "outputs": [byte(out1), byte(out2)],
                "driver_data_set": r64(dev + 0x98) == data,
                "global_set": r64(symbol("pd")) == data,
                "regmap_set": r64(data + 0x30) == regmap,
                "debugfs_set": r64(data + 0x38) == root, "events": events}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    cases = []
    for case in CASES:
        old, new = (exercise(path, case) for path in (args.stock, args.candidate))
        cases.append({"case": case, "match": old == new, "stock": old, "candidate": new})
    result = {c["case"]: c["stock"] for c in cases}
    passed = all(c["match"] for c in cases)
    passed &= result["get_valid"]["outputs"] == [5, 3]
    passed &= result["get_read_error"]["return"] == -5
    passed &= result["get_null_global"]["return"] == -22
    passed &= result["set_invalid_global"]["return"] == -22
    passed &= result["set_write_error"]["return"] == -5
    passed &= result["debug_set_error"]["return"] == 0
    passed &= result["probe_ok"]["return"] == 0
    passed &= all(result["probe_ok"][k] for k in ("driver_data_set", "global_set", "regmap_set", "debugfs_set"))
    for case, code in (("probe_alloc_fail", -12), ("probe_no_regmap", -19)):
        passed &= result[case]["return"] == code and not result[case]["driver_data_set"]
    sweep_digest = hashlib.sha256()
    failures = []
    for case in SWEEP:
        old, new = (exercise(path, case) for path in (args.stock, args.candidate))
        if old != new:
            failures.append({"case": case, "stock": old, "candidate": new})
        if case.startswith("get_val_"):
            value = int(case.removeprefix("get_val_"), 16)
            passed &= old["outputs"] == [value & 7 if value & 8 else 0,
                                          (value >> 4) & 7 if value & 128 else 0]
        elif case.startswith("debug_set_val_"):
            value = int(case.removeprefix("debug_set_val_"), 16)
            passed &= old["return"] == 0
            passed &= ["regmap_write", True, 0x7151, (value & 0x77) | 0x88] in old["events"]
        else:
            g, c = map(int, case.removeprefix("set_pair_").split("_"))
            passed &= ["regmap_write", True, 0x7151, g | (c << 4) | 0x88] in old["events"]
        sweep_digest.update(json.dumps([case, old], sort_keys=True).encode())
    passed &= not failures
    digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    print(json.dumps({"stock_sha256": digest(args.stock), "candidate_sha256": digest(args.candidate),
                      "match": passed, "case_count": len(cases), "cases": cases,
                      "sweep_count": len(SWEEP), "sweep_sha256": sweep_digest.hexdigest(),
                      "sweep_failures": failures}, indent=2))
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
