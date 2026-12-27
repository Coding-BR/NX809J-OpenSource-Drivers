#!/usr/bin/env python3
"""Compare microdump callbacks with synthetic SMEM and notifier services."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as a

CASES = ["init_ok", "init_error", "probe_ok", "probe_alloc_error", "probe_notifier_error",
         "remove", "other_event", "not_crashed", "data_null", "data_error", "reason_null",
         "reason_error", "disabled", "dump_ok", "dump_error"]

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
        def symbol(name):
            found = syms.get_symbol_by_name(name)
            if not found:
                raise ValueError("Missing symbol " + name)
            sym = found[0]
            map_section(sym["st_shndx"])
            return base(sym["st_shndx"]) + sym["st_value"]
        relevant = [elf.get_section_index(n) for n in (".text", ".init.text", ".exit.text")]
        for i in relevant:
            map_section(i)
        for rs in elf.iter_sections():
            if rs["sh_type"] != "SHT_RELA" or rs["sh_info"] not in relevant:
                continue
            table = elf.get_section(rs["sh_link"])
            for r in rs.iter_relocations():
                loc = base(rs["sh_info"]) + r["r_offset"]
                sym = table.get_symbol(r["r_info_sym"])
                kind, idx = r["r_info_type"], sym["st_shndx"]
                if idx == "SHN_UNDEF":
                    if kind in (282, 283):
                        calls[loc] = sym.name
                        continue
                    external_data = {"__this_module": 0x280000, "kmalloc_caches": 0x300000,
                                     "mem_alloc_profiling_key": 0x301000}
                    if sym.name not in external_data:
                        raise ValueError("Unexpected external relocation " + sym.name)
                    target = external_data[sym.name] + r["r_addend"]
                else:
                    if not isinstance(idx, int):
                        raise ValueError("Unexpected relocation target")
                    map_section(idx)
                    target = base(idx) + sym["st_value"] + r["r_addend"]
                word = struct.unpack("<I", uc.mem_read(loc, 4))[0]
                if kind == 275:
                    delta = ((target & ~4095) - (loc & ~4095)) >> 12
                    word = (word & ~((3 << 29) | (0x7ffff << 5))) | ((delta & 3) << 29) | (((delta >> 2) & 0x7ffff) << 5)
                elif kind == 277:
                    word = (word & ~(0xfff << 10)) | ((target & 0xfff) << 10)
                elif kind in (285, 286):
                    shift = 2 if kind == 285 else 3
                    word = (word & ~(0xfff << 10)) | (((target & 0xfff) >> shift) << 10)
                else:
                    raise ValueError("Unexpected relocation " + str(kind))
                uc.mem_write(loc, struct.pack("<I", word))
        uc.mem_map(0, 0x10000)
        uc.mem_map(0x200000, 0x100000)
        uc.mem_map(0x300000, 0x10000)
        data, pdev, notify, reason, payload, handle = [0x210000 + i*0x1000 for i in range(6)]
        def w64(addr, value):
            uc.mem_write(addr, struct.pack("<Q", value & 0xffffffffffffffff))
        def w32(addr, value):
            uc.mem_write(addr, struct.pack("<I", value & 0xffffffff))
        def r64(addr):
            return struct.unpack("<Q", uc.mem_read(addr, 8))[0]
        def r32(addr):
            return struct.unpack("<I", uc.mem_read(addr, 4))[0]
        if case not in ("probe_ok", "probe_alloc_error", "probe_notifier_error", "init_ok", "init_error"):
            w64(symbol("drv"), data)
            w64(data, pdev + 0x10)
            w64(data + 8, handle)
        w32(symbol("enable_microdump"), int(case not in ("disabled",)))
        uc.mem_write(notify + 8, bytes([int(case != "not_crashed")]))
        events = []
        def hook(machine, address, _size, _unused):
            if address not in calls:
                return
            name = calls[address]
            x = [machine.reg_read(r) for r in (a.UC_ARM64_REG_X0, a.UC_ARM64_REG_X1, a.UC_ARM64_REG_X2)]
            result = 0
            if name == "__kmalloc_cache_noprof":
                events.append([name])
                result = 0 if case == "probe_alloc_error" else data
            elif name == "qcom_register_ssr_notifier":
                events.append([name, x[1] == data + 0x10])
                result = -5 if case == "probe_notifier_error" else handle
            elif name == "qcom_unregister_ssr_notifier":
                events.append([name, x[0] == handle, x[1] == data + 0x10])
            elif name == "kfree":
                events.append([name, x[0] == data])
            elif name == "__platform_driver_register":
                events.append([name, x[0] == symbol("microdump_driver")])
                result = -5 if case == "init_error" else 0
            elif name == "platform_driver_unregister":
                events.append([name, x[0] == symbol("microdump_driver")])
            elif name == "qcom_smem_get":
                events.append([name, x[0], x[1]])
                if x[1] == 611:
                    result = 0 if case == "data_null" else -5 if case == "data_error" else payload
                    w64(x[2], 64)
                elif x[1] == 421:
                    result = 0 if case == "reason_null" else -5 if case == "reason_error" else reason
                    w64(x[2], 16)
                else:
                    raise ValueError("Unexpected SMEM item")
            elif name == "qcom_dump":
                head = x[0]
                first = r64(head)
                second = r64(first)
                events.append([name, x[1] == pdev + 0x10,
                               r64(first + 24) == reason, r64(first + 32),
                               r64(second + 24) == payload, r64(second + 32),
                               r64(second) == head, r32(symbol("start_qcomdump"))])
                result = -5 if case == "dump_error" else 0
            elif name == "_printk":
                events.append([name])
            else:
                raise ValueError("Unexpected call " + name)
            machine.reg_write(a.UC_ARM64_REG_X0, result & 0xffffffffffffffff)
            machine.reg_write(a.UC_ARM64_REG_PC, address + 4)
        uc.hook_add(UC_HOOK_CODE, hook)
        if case.startswith("init_"):
            name, args = "init_module", []
        elif case.startswith("probe_"):
            name, args = "microdump_probe", [pdev]
        elif case == "remove":
            name, args = "cleanup_module", []
        else:
            name, args = "microdump_modem_ssr_notifier_nb", [data + 0x10, 0 if case == "other_event" else 2, notify]
        for reg, value in zip((a.UC_ARM64_REG_X0, a.UC_ARM64_REG_X1, a.UC_ARM64_REG_X2), args):
            uc.reg_write(reg, value)
        uc.reg_write(a.UC_ARM64_REG_SP, 0x2f0000)
        uc.reg_write(a.UC_ARM64_REG_X30, 0x400000)
        uc.emu_start(symbol(name), 0x400000, count=10000)
        ret = uc.reg_read(a.UC_ARM64_REG_W0)
        if ret & 0x80000000:
            ret -= 1 << 32
        return {"return": None if case == "remove" else ret,
                "start_qcomdump": r32(symbol("start_qcomdump")),
                "driver_present": bool(r64(symbol("drv"))), "events": events}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    results = []
    for case in CASES:
        old, new = (exercise(path, case) for path in (args.stock, args.candidate))
        results.append({"case": case, "match": old == new, "stock": old, "candidate": new})
    expected = [0, -5, 0, -12, -22, None, 1, 1, 1, 1, 1, 1, 1, 1, 1]
    passed = all(r["match"] and r["stock"]["return"] == e for r, e in zip(results, expected))
    passed &= all(r["stock"]["start_qcomdump"] == 0 for r in results)
    passed &= all(any(e[0] == "qcom_dump" for e in r["stock"]["events"]) == (r["case"] in ("dump_ok", "dump_error"))
                  for r in results)
    digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    print(json.dumps({"stock_sha256": digest(args.stock), "candidate_sha256": digest(args.candidate),
                      "match": passed, "case_count": len(results), "cases": results}, indent=2))
    if not passed:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
