#!/usr/bin/env python3
"""Compare the original and reconstructed thermal driver with simulated services."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm

CASES = ("probe_ok", "probe_property_error", "probe_alloc_error", "probe_defer",
         "probe_scmi_error", "probe_protocol_error", "probe_log_error",
         "probe_get_error", "probe_zone_error", "get_ok", "get_error", "get_no_ops",
         "set_ok", "set_error", "set_no_ops", "set_no_log", "remove", "remove_no_zone")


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
        uc.mem_map(0x15000000, 0x10000)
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

        data, pdev, sdev, handle, ops, ph, zone, log = (0x220000 + i * 0x1000 for i in range(8))
        task, out = 0x230000, 0x231000
        protocol, get, set_ = 0x15000100, 0x15000200, 0x15000300
        def w64(p, v): uc.mem_write(p, struct.pack("<Q", v & 0xffffffffffffffff))
        def w32(p, v): uc.mem_write(p, struct.pack("<I", v & 0xffffffff))
        def r64(p): return struct.unpack("<Q", uc.mem_read(p, 8))[0]
        def r32(p): return struct.unpack("<I", uc.mem_read(p, 4))[0]
        def string(p):
            b = bytearray()
            for i in range(256):
                c = uc.mem_read(p + i, 1)[0]
                if not c: break
                b.append(c)
            return b.decode(errors="replace")
        def symbol(name):
            sym = syms.get_symbol_by_name(name)[0]
            return addresses[sym["st_shndx"]] + sym["st_value"]
        for ptr, hash_ in ((protocol, 0xba275a91), (get, 0x43a31ae8), (set_, 0x678af2b7)):
            w32(ptr - 4, hash_)
        w64(pdev + 0x2f8, 0x240000)
        w64(sdev + 0x3a0, handle)
        w64(handle + 0x18, protocol)
        w64(ops, set_)
        w64(ops + 8, get)
        w64(task + 0x710, 0x12345678)
        uc.mem_write(task + 0x910, b"test-task\0")
        if not case.startswith("probe_"):
            uc.mem_write(data, b"cpu-hw-trip-3\0")
            for offset, ptr in ((0x18, sdev), (0x20, pdev + 0x10),
                                (0x28, 0 if case.endswith("no_ops") else ops),
                                (0x30, ph), (0x38, 0 if case == "remove_no_zone" else zone),
                                (0x48, 0 if case == "set_no_log" else log)):
                w64(data + offset, ptr)
            w32(data + 0x40, 3)
            w64(pdev + 0xa8, data)
        events = []
        regs = [getattr(arm, f"UC_ARM64_REG_X{i}") for i in range(8)]
        def hook(machine, addr, _size, _user):
            word = struct.unpack("<I", machine.mem_read(addr, 4))[0]
            if word & 0xffffffe0 == 0xd5384100:
                machine.reg_write(getattr(arm, "UC_ARM64_REG_X" + str(word & 31)), task)
                machine.reg_write(arm.UC_ARM64_REG_PC, addr + 4)
                return
            if addr not in calls and addr not in (protocol, get, set_):
                return
            name = calls.get(addr, {protocol: "protocol", get: "get", set_: "set"}.get(addr))
            x = [machine.reg_read(reg) for reg in regs]
            ret = 0
            if name == "of_property_read_variable_u32_array":
                events.append([name, string(x[1]), x[3], x[4]])
                if case == "probe_property_error": ret = -22
                else: w32(x[2], 3); ret = 1
            elif name == "devm_kmalloc":
                events.append([name, x[1], x[2]])
                ret = 0 if case == "probe_alloc_error" else data
            elif name == "platform_get_qcom_scmi_device":
                events.append([name, x[0]])
                ret = (-517 if case == "probe_defer" else -19 if case == "probe_scmi_error" else sdev)
            elif name == "protocol":
                events.append([name, x[0] == sdev, x[1]])
                w64(x[2], ph)
                ret = -22 if case == "probe_protocol_error" else ops
            elif name == "snprintf":
                fmt = string(x[2])
                events.append([name, fmt, x[3] & 0xffffffff])
                value = (fmt % (x[3] & 0xffffffff)).encode()
                machine.mem_write(x[0], value[:x[1]-1] + b"\0")
                ret = len(value)
            elif name == "ipc_log_context_create":
                events.append([name, x[0], string(x[1]), x[2]])
                ret = 0 if case == "probe_log_error" else log
            elif name == "get":
                events.append([name, x[0] == ph, x[2], x[3], x[4], x[5], r32(x[1])])
                ret = -5 if case in ("probe_get_error", "get_error") else 0
                if not ret: w32(x[1], 72000)
            elif name == "set":
                events.append([name, x[0] == ph, x[2], x[3], x[4], r32(x[1]), r32(x[1]+4)])
                ret = -5 if case == "set_error" else 0
            elif name == "thermal_zone_device_register_with_trips":
                events.append([name, string(x[0]), x[2], x[3] == data,
                               r32(x[1]), r32(x[1]+4), r32(x[1]+8),
                               machine.mem_read(x[1]+12, 1)[0], x[6], x[7]])
                ret = -22 if case == "probe_zone_error" else zone
            elif name == "thermal_zone_device_priv":
                ret = data
            elif name == "ipc_log_string":
                events.append([name, string(x[1]), string(x[2]), string(x[3]), x[4] & 0xffffffff])
            elif name == "sched_clock":
                ret = 987654321
            elif name == "_dev_err":
                events.append([name, string(x[1])])
            elif name in ("thermal_zone_device_unregister", "ipc_log_context_destroy"):
                events.append([name, x[0] in (zone, log)])
            else:
                raise ValueError("Unexpected kernel call " + str(name))
            machine.reg_write(arm.UC_ARM64_REG_X0, ret & 0xffffffffffffffff)
            machine.reg_write(arm.UC_ARM64_REG_PC, machine.reg_read(arm.UC_ARM64_REG_X30))

        uc.hook_add(UC_HOOK_CODE, hook)
        if case.startswith("probe_"):
            fn, args = "qcom_dynamic_hw_thermal_trip_probe", (pdev,)
        elif case.startswith("get_"):
            fn, args = "qcom_dynamic_hw_get_cur_trip", (zone, out)
        elif case.startswith("set_"):
            fn, args = "qcom_dynamic_hw_set_trip_temp", (zone, 0, 81000)
        else:
            fn, args = "qcom_dynamic_hw_thermal_trip_remove", (pdev,)
        for reg, val in zip(regs, args): uc.reg_write(reg, val)
        uc.reg_write(arm.UC_ARM64_REG_SP, 0x2f0000)
        uc.reg_write(arm.UC_ARM64_REG_X30, 0x400000)
        uc.emu_start(symbol(fn), 0x400000, count=30000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != 0x400000:
            raise ValueError(f"{case} did not return")
        result = uc.reg_read(arm.UC_ARM64_REG_W0)
        if result & 0x80000000: result -= 1 << 32
        return {"return": None if case.startswith("remove") else result,
                "out": r32(out), "driver_data_set": r64(pdev + 0xa8) == data,
                "zone_set": r64(data + 0x38) == zone, "last_temp": r32(data + 0x50),
                "last_time": r64(data + 0x58), "events": events}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    cases = []
    for case in CASES:
        old, new = (exercise(path, case) for path in (a.stock, a.candidate))
        cases.append({"case": case, "match": old == new, "stock": old, "candidate": new})
    result = {row["case"]: row["stock"] for row in cases}
    passed = all(row["match"] for row in cases)
    passed &= result["probe_ok"]["return"] == 0 and result["get_ok"]["out"] == 72000
    passed &= result["set_ok"]["last_temp"] == 81000 and result["set_error"]["return"] == -5
    passed &= result["probe_defer"]["return"] == -517 and result["get_no_ops"]["return"] == -1
    passed &= result["probe_ok"]["driver_data_set"] and result["probe_ok"]["zone_set"]
    for case, code in (("probe_property_error", -19), ("probe_alloc_error", -12),
                       ("probe_scmi_error", -19), ("probe_protocol_error", -22), ("probe_zone_error", -22)):
        passed &= result[case]["return"] == code and not result[case]["driver_data_set"]
    for case, initial in (("probe_ok", 72000), ("probe_log_error", 72000), ("probe_get_error", 0)):
        zones = [e for e in result[case]["events"] if e[0] == "thermal_zone_device_register_with_trips"]
        passed &= len(zones) == 1 and zones[0][1:5] == ["cpu-hw-trip-3", 1, True, initial]
    digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    print(json.dumps({"stock_sha256": digest(a.stock), "candidate_sha256": digest(a.candidate),
                      "match": bool(passed), "case_count": len(cases), "cases": cases}, indent=2))
    if not passed: raise SystemExit(1)


if __name__ == "__main__":
    main()
