#!/usr/bin/env python3
"""Compare DDR cooling callbacks with synthetic cooling and interconnect state."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm

CASES = [
    ("get_cur", 1, 0), ("get_max", 1, 0), ("set", 4, 0),
    ("set", 1, 0), ("set", 2, 0), ("set", 3, 0), ("set", 2, -5),
]


def exercise(path, operation, value, icc_result):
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
        text = elf.get_section_index(".text")
        map_section(text)
        for rels in elf.iter_sections():
            if rels["sh_type"] != "SHT_RELA" or rels["sh_info"] != text:
                continue
            table = elf.get_section(rels["sh_link"])
            for rel in rels.iter_relocations():
                loc = base(text) + rel["r_offset"]
                sym = table.get_symbol(rel["r_info_sym"])
                kind, idx = rel["r_info_type"], sym["st_shndx"]
                if idx == "SHN_UNDEF":
                    if kind not in (282, 283):
                        raise ValueError("Unexpected external relocation")
                    calls[loc] = sym.name
                    continue
                if not isinstance(idx, int):
                    raise ValueError("Unsupported relocation target")
                map_section(idx)
                target = base(idx) + sym["st_value"] + rel["r_addend"]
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
        cdev, data, table, output, icc = 0x201000, 0x202000, 0x203000, 0x204000, 0x205000
        uc.mem_write(cdev + 0x3b0, struct.pack("<Q", data))
        uc.mem_write(data, struct.pack("<II", 1, 3))
        uc.mem_write(data + 0x10, struct.pack("<Q", icc))
        uc.mem_write(data + 0x20, struct.pack("<Q", table))
        uc.mem_write(table, struct.pack("<IIII", 400, 300, 200, 100))
        events = []
        def hook(machine, address, _size, _data):
            if address not in calls:
                return
            name = calls[address]
            if name == "icc_set_bw":
                args = [machine.reg_read(r) for r in (arm.UC_ARM64_REG_X0, arm.UC_ARM64_REG_X1, arm.UC_ARM64_REG_X2)]
                events.append([name, *args])
                result = icc_result
            elif name == "_dev_err":
                events.append([name])
                result = 0
            else:
                raise ValueError("Unexpected call " + name)
            machine.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)
            machine.reg_write(arm.UC_ARM64_REG_PC, address + 4)
        uc.hook_add(UC_HOOK_CODE, hook)
        name = {"get_cur": "ddr_get_cur_state", "get_max": "ddr_get_max_state", "set": "ddr_set_cur_state"}[operation]
        fn = symbol(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, cdev)
        uc.reg_write(arm.UC_ARM64_REG_X1, value if operation == "set" else output)
        uc.reg_write(arm.UC_ARM64_REG_SP, 0x20f000)
        uc.reg_write(arm.UC_ARM64_REG_X30, 0x400000)
        uc.emu_start(base(fn["st_shndx"]) + fn["st_value"], 0x400000, count=2000)
        ret = uc.reg_read(arm.UC_ARM64_REG_W0)
        if ret & 0x80000000:
            ret -= 1 << 32
        return {"return": ret, "state": struct.unpack("<I", uc.mem_read(data, 4))[0],
                "output": struct.unpack("<Q", uc.mem_read(output, 8))[0], "events": events}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    results = []
    for op, value, error in CASES:
        old, new = (exercise(path, op, value, error) for path in (a.stock, a.candidate))
        results.append({"operation": op, "value": value, "icc_result": error,
                        "match": old == new, "stock": old, "candidate": new})
    expected = [0, 0, -22, 0, 0, 0, -5]
    passed = all(r["match"] and r["stock"]["return"] == e for r, e in zip(results, expected))
    passed &= results[0]["stock"]["output"] == 1 and results[1]["stock"]["output"] == 3
    passed &= results[4]["stock"]["state"] == 2 and results[5]["stock"]["state"] == 3
    passed &= results[6]["stock"]["state"] == 1
    passed &= all(not results[i]["stock"]["events"] for i in (0, 1, 2, 3))
    passed &= results[4]["stock"]["events"] == [["icc_set_bw", 0x205000, 0, 200]]
    passed &= results[5]["stock"]["events"] == [["icc_set_bw", 0x205000, 0, 100]]
    passed &= results[6]["stock"]["events"] == [["icc_set_bw", 0x205000, 0, 200], ["_dev_err"]]
    digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    print(json.dumps({"stock_sha256": digest(a.stock), "candidate_sha256": digest(a.candidate),
                      "match": passed, "cases": results}, indent=2))
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
