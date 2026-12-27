#!/usr/bin/env python3
"""Compare Qualcomm devfreq cooling probe and callbacks on synthetic kernel state."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as a

CASES = ["success", "alloc", "no_device", "no_link", "dormant", "count_error",
         "table_alloc", "opp_error", "qos_error", "thermal_error", "get_cur",
         "get_max", "set_invalid", "set_same", "set_ok", "set_error", "remove"]

def exercise(path, case):
    with path.open("rb") as f:
        elf = ELFFile(f)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64")
        syms = elf.get_section_by_name(".symtab")
        uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        base = lambda i: 0x10000000 + i * 0x100000
        mapped, calls = set(), {}
        def map_section(i):
            if i in mapped:
                return
            sec = elf.get_section(i)
            size = max(4096, (sec["sh_size"] + 4095) & ~4095)
            if size > 0x100000:
                raise ValueError("Section too large")
            uc.mem_map(base(i), size)
            if sec["sh_type"] != "SHT_NOBITS":
                uc.mem_write(base(i), sec.data())
            mapped.add(i)
        ti = elf.get_section_index(".text")
        map_section(ti)
        for rs in elf.iter_sections():
            if rs["sh_type"] != "SHT_RELA" or rs["sh_info"] != ti:
                continue
            table = elf.get_section(rs["sh_link"])
            for r in rs.iter_relocations():
                loc = base(ti) + r["r_offset"]
                sym = table.get_symbol(r["r_info_sym"])
                kind, idx = r["r_info_type"], sym["st_shndx"]
                if idx == "SHN_UNDEF":
                    if kind not in (282, 283):
                        raise ValueError("Unexpected external relocation")
                    calls[loc] = sym.name
                    continue
                if not isinstance(idx, int):
                    raise ValueError("Unexpected target")
                map_section(idx)
                target = base(idx) + sym["st_value"] + r["r_addend"]
                word = struct.unpack("<I", uc.mem_read(loc, 4))[0]
                if kind == 275:
                    delta = ((target & ~4095) - (loc & ~4095)) >> 12
                    word = (word & ~((3 << 29) | (0x7ffff << 5))) | ((delta & 3) << 29) | (((delta >> 2) & 0x7ffff) << 5)
                elif kind == 277:
                    word = (word & ~(0xfff << 10)) | ((target & 0xfff) << 10)
                else:
                    raise ValueError("Unexpected relocation " + str(kind))
                uc.mem_write(loc, struct.pack("<I", word))
        uc.mem_map(0, 0x10000)
        uc.mem_map(0x200000, 0x100000)
        pdev, node, data, supplier, link, freqs, cdev, opp, output = [
            0x210000 + i * 0x1000 for i in range(9)]
        def w64(addr, val):
            uc.mem_write(addr, struct.pack("<Q", val & 0xffffffffffffffff))
        def w32(addr, val):
            uc.mem_write(addr, struct.pack("<I", val & 0xffffffff))
        def r64(addr):
            return struct.unpack("<Q", uc.mem_read(addr, 8))[0]
        def r32(addr):
            return struct.unpack("<I", uc.mem_read(addr, 4))[0]
        w64(pdev + 0x2f8, node)
        w32(link + 0x3c0, 0 if case == "dormant" else 1)
        if case.startswith(("get_", "set_")) or case == "remove":
            w64(cdev + 0x3b0, data)
            w64(data + 8, pdev + 0x10)
            w64(data + 0x10, supplier + 0x10)
            w64(data + 0x18, freqs)
            w32(data + 0x20, 1)
            w32(data + 0x24, 2)
            uc.mem_write(freqs, struct.pack("<QQQ", 900001, 600000, 100001))
            w64(pdev + 0xa8, data)
            w64(data + 0x80, cdev)
        events = []
        allocation_count = 0
        levels = [900000123, 600000000, 100000001]
        regs = [a.UC_ARM64_REG_X0, a.UC_ARM64_REG_X1, a.UC_ARM64_REG_X2,
                a.UC_ARM64_REG_X3, a.UC_ARM64_REG_X4, a.UC_ARM64_REG_X5]
        def cstring(addr):
            out = bytearray()
            for i in range(512):
                c = uc.mem_read(addr + i, 1)[0]
                if c == 0:
                    return out.decode()
                out.append(c)
            raise ValueError("Unterminated string")
        def hook(machine, address, _size, _unused):
            nonlocal allocation_count
            if address not in calls:
                return
            name = calls[address]
            x = [machine.reg_read(r) for r in regs]
            result = 0
            if name == "devm_kmalloc":
                allocation_count += 1
                events.append([name, x[1]])
                result = (0 if (case == "alloc" and allocation_count == 1) or
                          (case == "table_alloc" and allocation_count == 2)
                          else data if allocation_count == 1 else freqs)
            elif name == "__of_parse_phandle_with_args":
                events.append([name])
                w64(x[5], node)
            elif name == "of_find_device_by_node":
                events.append([name, x[0] == node])
                result = 0 if case == "no_device" else supplier
            elif name == "device_link_add":
                events.append([name, x[0] == pdev + 0x10, x[1] == supplier + 0x10, x[2]])
                result = 0 if case == "no_link" else link
            elif name == "put_device":
                events.append([name, x[0] == supplier + 0x10])
            elif name == "dev_pm_opp_get_opp_count":
                events.append([name, x[0] == supplier + 0x10])
                result = -5 if case == "count_error" else len(levels)
            elif name == "dev_pm_opp_find_freq_floor":
                limit = r64(x[1])
                events.append([name, x[0] == supplier + 0x10, limit])
                if case == "opp_error":
                    result = -5
                else:
                    freq = next((v for v in levels if v <= limit), None)
                    if freq is None:
                        raise ValueError("Invalid floor request")
                    w64(x[1], freq)
                    result = opp
            elif name == "dev_pm_opp_put":
                events.append([name, x[0] == opp])
            elif name == "dev_pm_qos_add_request":
                events.append([name, x[0] == supplier + 0x10, x[1] == data + 0x30, x[2], x[3]])
                result = -5 if case == "qos_error" else 0
            elif name == "thermal_cooling_device_register":
                events.append([name, cstring(x[0]), x[1] == data])
                result = -5 if case == "thermal_error" else cdev
            elif name == "dev_pm_qos_remove_request":
                events.append([name, x[0] == data + 0x30])
            elif name == "dev_pm_qos_update_request":
                events.append([name, x[0] == data + 0x30, x[1]])
                result = -5 if case == "set_error" else 0
            elif name == "thermal_cooling_device_unregister":
                events.append([name, x[0] == cdev])
            elif name == "_dev_err":
                events.append([name, cstring(x[1])])
            else:
                raise ValueError("Unexpected call " + name)
            machine.reg_write(a.UC_ARM64_REG_X0, result & 0xffffffffffffffff)
            machine.reg_write(a.UC_ARM64_REG_PC, address + 4)
        uc.hook_add(UC_HOOK_CODE, hook)
        name = ("devfreq_cdev_get_state" if case == "get_cur" else
                "devfreq_cdev_get_max_state" if case == "get_max" else
                "devfreq_cdev_set_state" if case.startswith("set_") else
                "devfreq_cdev_remove" if case == "remove" else "devfreq_cdev_probe")
        found = syms.get_symbol_by_name(name)
        if not found:
            raise ValueError("Missing " + name)
        fn = found[0]
        uc.reg_write(a.UC_ARM64_REG_X0, cdev if case.startswith(("get_", "set_")) else pdev)
        uc.reg_write(a.UC_ARM64_REG_X1, output if case.startswith("get_") else
                     {"set_invalid": 3, "set_same": 1, "set_ok": 2, "set_error": 2}.get(case, 0))
        uc.reg_write(a.UC_ARM64_REG_SP, 0x2f0000)
        uc.reg_write(a.UC_ARM64_REG_X30, 0x400000)
        uc.emu_start(base(fn["st_shndx"]) + fn["st_value"], 0x400000, count=10000)
        ret = uc.reg_read(a.UC_ARM64_REG_W0)
        if ret & 0x80000000:
            ret -= 1 << 32
        return {"return": ret if case != "remove" else None, "current": r32(data + 0x20),
                "max": r32(data + 0x24), "table": [r64(freqs + 8*i) for i in range(3)],
                "registered": r64(pdev + 0xa8) == data, "cdev": r64(data + 0x80) == cdev,
                "output": r64(output), "events": events}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    results = []
    for case in CASES:
        old, new = (exercise(path, case) for path in (args.stock, args.candidate))
        results.append({"case": case, "match": old == new, "stock": old, "candidate": new})
    expected = [0, -12, -19, -19, -517, -12, -12, -5, -5, -5, 0, 0, -22, 0, 0, -5, None]
    passed = all(r["match"] and r["stock"]["return"] == e for r, e in zip(results, expected))
    passed &= results[0]["stock"]["table"] == [900001, 600000, 100001]
    passed &= results[0]["stock"]["registered"] and results[0]["stock"]["cdev"]
    passed &= not any(r["stock"]["registered"] for r in results[1:10])
    passed &= results[8]["stock"]["events"][-1][0] == "dev_pm_qos_remove_request"
    passed &= results[9]["stock"]["events"][-1][0] == "dev_pm_qos_remove_request"
    passed &= results[10]["stock"]["output"] == 1 and results[11]["stock"]["output"] == 2
    passed &= results[14]["stock"]["current"] == 2 and results[15]["stock"]["current"] == 1
    digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    print(json.dumps({"stock_sha256": digest(args.stock), "candidate_sha256": digest(args.candidate),
                      "match": passed, "cases": results}, indent=2))
    if not passed:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
