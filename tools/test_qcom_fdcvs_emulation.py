#!/usr/bin/env python3
"""Compare FDCVS ARM64 callbacks using synthetic kernel and QMP services."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm

CASES = ("probe_ok", "probe_alloc_fail", "probe_index_fail", "probe_interval_fail",
         "probe_qmp_fail", "remove", "index_show", "interval_show",
         "interval_ok", "interval_invalid", "index_invalid", "index_range",
         "index_same", "index_wait", "index_enable", "index_change",
         "index_disable", "index_send_fail", "index_same_wait")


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
            size = max(4096, (section["sh_size"] + 4095) & ~4095)
            uc.mem_map(base, size)
            if section["sh_type"] != "SHT_NOBITS":
                uc.mem_write(base, section.data())
        uc.mem_map(0x14000000, 0x10000)
        uc.mem_map(0x200000, 0x100000)
        calls = {}
        attributes = {}
        for name in ("profile_index", "profile_interval"):
            sym = syms.get_symbol_by_name("dev_attr_" + name)[0]
            attributes[addresses[sym["st_shndx"]] + sym["st_value"]] = name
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
                else:
                    raise ValueError(f"Unsupported relocation {kind}")
                uc.mem_write(loc, struct.pack("<I", word))

        dev, data, qmp, buf, task = 0x210010, 0x220000, 0x230000, 0x250000, 0x260000
        def w32(p, v): uc.mem_write(p, struct.pack("<I", v & 0xffffffff))
        def w64(p, v): uc.mem_write(p, struct.pack("<Q", v & 0xffffffffffffffff))
        def r32(p): return struct.unpack("<I", uc.mem_read(p, 4))[0]
        def r64(p): return struct.unpack("<Q", uc.mem_read(p, 8))[0]
        def string(p):
            out = bytearray()
            for i in range(256):
                c = uc.mem_read(p + i, 1)[0]
                if not c:
                    break
                out.append(c)
            return out.decode(errors="replace")
        w64(dev + 0x98, data)
        w64(data + 0x30, qmp)
        w32(data + 0x38, 2)
        w32(data + 0x3c, 2)
        w32(data + 0x40, 250)
        w64(data + 0x48, 1_000_000_000)
        w64(data + 0x50, 1_000_000_000)
        w64(task + 0x710, 0x12345678)
        values = {"interval_ok": "17", "interval_invalid": "bad",
                  "index_invalid": "bad", "index_range": "11",
                  "index_same": "2", "index_same_wait": "2",
                  "index_enable": "3", "index_change": "3",
                  "index_disable": "0", "index_send_fail": "3", "index_wait": "3"}
        uc.mem_write(buf, (values.get(case, "0") + "\0").encode())
        if case == "index_enable":
            w32(data + 0x3c, 0)
        events = []
        ticks = iter([1_010_000_000 if case in ("index_wait", "index_same_wait") else
                      2_000_000_000, 2_000_001_000])
        regs = (arm.UC_ARM64_REG_X0, arm.UC_ARM64_REG_X1, arm.UC_ARM64_REG_X2,
                arm.UC_ARM64_REG_X3)
        def hook(machine, addr, _size, _user):
            word = struct.unpack("<I", machine.mem_read(addr, 4))[0]
            # Supply the synthetic current task for the kernel stack canary.
            if word & 0xffffffe0 == 0xd5384100:
                reg = getattr(arm, "UC_ARM64_REG_X" + str(word & 31))
                machine.reg_write(reg, task)
                machine.reg_write(arm.UC_ARM64_REG_PC, addr + 4)
                return
            if addr not in calls:
                return
            name = calls[addr]
            x = [machine.reg_read(reg) for reg in regs]
            result = 0
            if name == "ktime_get":
                result = next(ticks)
            elif name == "kstrtouint":
                value = string(x[0])
                try:
                    n = int(value, 0)
                    if not 0 <= n <= 0xffffffff:
                        raise ValueError()
                    w32(x[2], n)
                except ValueError:
                    result = -22
            elif name == "scnprintf":
                fmt = string(x[2])
                value = (fmt % (x[3] & 0xffffffff)).encode()
                value = value[:max(0, x[1] - 1)]
                machine.mem_write(x[0], value + b"\0")
                result = len(value)
            elif name == "qmp_send":
                events.append([name, string(x[1]), x[2]])
                result = -5 if case == "index_send_fail" else 0
            elif name in ("mutex_lock", "mutex_unlock"):
                events.append([name])
            elif name == "_printk":
                events.append([name, string(x[0]), x[1] & 0xffffffff])
            elif name == "devm_kmalloc":
                events.append([name, x[1], x[2]])
                result = 0 if case == "probe_alloc_fail" else data
            elif name in ("device_create_file", "device_remove_file"):
                if x[1] not in attributes:
                    raise ValueError(f"{name} unexpected attribute {x[1]:x} at {addr:x}")
                attr_name = attributes[x[1]]
                events.append([name, attr_name])
                if name == "device_create_file" and (
                    (case == "probe_index_fail" and attr_name == "profile_index") or
                    (case == "probe_interval_fail" and attr_name == "profile_interval")):
                    result = -5
            elif name == "qmp_get":
                events.append([name])
                result = -517 if case == "probe_qmp_fail" else qmp
            elif name == "qmp_put":
                events.append([name, x[0] == qmp])
            elif name == "__mutex_init":
                events.append([name, string(x[1])])
            elif name == "_dev_err":
                events.append([name, string(x[1])])
            else:
                raise ValueError("Unexpected kernel call " + name)
            machine.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)
            machine.reg_write(arm.UC_ARM64_REG_PC, machine.reg_read(arm.UC_ARM64_REG_X30))
        uc.hook_add(UC_HOOK_CODE, hook)
        if case.startswith("probe"):
            fn, args = "fdcvs_probe", (dev - 0x10,)
        elif case == "remove":
            fn, args = "fdcvs_remove", (dev - 0x10,)
        elif case.endswith("show"):
            fn, args = ("profile_index_show" if case == "index_show" else "profile_interval_show"), (dev, 0, buf)
            uc.mem_write(buf, bytes(256))
        else:
            fn = "profile_interval_store" if case.startswith("interval_") else "profile_index_store"
            args = (dev, 0, buf, 4)
        for reg, value in zip(regs, args):
            uc.reg_write(reg, value)
        uc.reg_write(arm.UC_ARM64_REG_SP, 0x2f0000)
        uc.reg_write(arm.UC_ARM64_REG_X30, 0x400000)
        sym = syms.get_symbol_by_name(fn)[0]
        uc.emu_start(addresses[ti] + sym["st_value"], 0x400000, count=30000)
        result = uc.reg_read(arm.UC_ARM64_REG_X0)
        width = 32 if case.startswith("probe") else 64
        result &= (1 << width) - 1
        if result & (1 << (width - 1)):
            result -= 1 << width
        return {"return": None if case == "remove" else result,
                "data": [r32(data + 0x38), r32(data + 0x3c), r32(data + 0x40),
                         r64(data + 0x48), r64(data + 0x50)],
                "driver_data_set": r64(dev + 0x98) == data,
                "output": string(buf) if case.endswith("show") else None, "events": events}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    cases = []
    for case in CASES:
        old, new = (exercise(path, case) for path in (args.stock, args.candidate))
        cases.append({"case": case, "match": old == new, "stock": old, "candidate": new})
    results = {c["case"]: c["stock"] for c in cases}
    passed = all(c["match"] for c in cases)
    passed &= results["probe_ok"]["return"] == 0 and results["probe_alloc_fail"]["return"] == -12
    passed &= results["probe_qmp_fail"]["return"] == -517
    passed &= results["index_range"]["return"] == -22 and results["index_wait"]["return"] == -16
    passed &= results["index_enable"]["data"][1] == 3 and results["index_disable"]["data"][1] == 0
    passed &= results["index_send_fail"]["data"][1] == 2
    passed &= results["probe_interval_fail"]["events"][-1] == ["device_remove_file", "profile_index"]
    passed &= results["probe_qmp_fail"]["events"][-2:] == [
        ["device_remove_file", "profile_interval"], ["device_remove_file", "profile_index"]]
    digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    print(json.dumps({"stock_sha256": digest(args.stock), "candidate_sha256": digest(args.candidate),
                      "match": passed, "case_count": len(cases), "cases": cases}, indent=2))
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
