#!/usr/bin/env python3
"""Compare OCP notifier parsing and callbacks on synthetic kernel services."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as a

CASES = ["read_first", "read_second", "read_index", "read_short", "read_error",
         "log_zero", "log_cached", "log_lookup", "log_defer", "log_missing",
         "log_idr_error", "log_printk", "ocp_ok", "ocp_zero", "ocp_error",
         "alarm_ok", "alarm_error", "remove"]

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
                    raise ValueError("Unexpected relocation target")
                map_section(idx)
                target = base(idx) + sym["st_value"] + r["r_addend"]
                word = struct.unpack("<I", uc.mem_read(loc, 4))[0]
                if kind == 275:
                    delta = ((target & ~4095) - (loc & ~4095)) >> 12
                    word = (word & ~((3 << 29) | (0x7ffff << 5))) | ((delta & 3) << 29) | (((delta >> 2) & 0x7ffff) << 5)
                elif kind == 277:
                    word = (word & ~(0xfff << 10)) | ((target & 0xfff) << 10)
                elif kind in (282, 283):
                    word = (word & ~0x3ffffff) | (((target - loc) >> 2) & 0x3ffffff)
                else:
                    raise ValueError("Unexpected relocation " + str(kind))
                uc.mem_write(loc, struct.pack("<I", word))
        uc.mem_map(0, 0x10000)
        uc.mem_map(0x200000, 0x100000)
        dev, info, entry, buf, pdev, rdev, reg, constraints, name_addr, label = [
            0x210000 + i*0x1000 for i in range(10)]
        def w64(addr, val):
            uc.mem_write(addr, struct.pack("<Q", val & 0xffffffffffffffff))
        def w32(addr, val):
            uc.mem_write(addr, struct.pack("<I", val & 0xffffffff))
        def r64(addr):
            return struct.unpack("<Q", uc.mem_read(addr, 8))[0]
        def cstring(addr):
            out = bytearray()
            for i in range(512):
                c = uc.mem_read(addr + i, 1)[0]
                if not c:
                    return out.decode()
                out.append(c)
            raise ValueError("Unterminated string")
        w64(dev, pdev)
        w64(info, buf)
        w32(info + 8, 2)
        w64(info + 16, buf + 0x100)
        w64(dev + 0x20, buf)
        w32(dev + 0x28, 2)
        w64(dev + 0x30, buf + 0x100)
        w64(dev + 0x38, buf)
        w32(dev + 0x40, 2)
        w64(dev + 0x48, buf + 0x200)
        w64(pdev + 0xa8, dev)
        uc.mem_write(buf, bytes([0, 0, 0xb2, 0x78]) if case == "ocp_zero"
                     else bytes([0xa5, 0x34, 0xb2, 0x78]))
        uc.mem_write(name_addr, b"test-regulator\0")
        uc.mem_write(label, b"test-label\0")
        w64(reg + 0x78, rdev)
        w64(rdev + 0x478, constraints)
        w64(constraints, name_addr)
        ppid = 0 if case in ("log_zero", "ocp_zero") else 0xa34
        uc.mem_write(entry, struct.pack("<HB", ppid, 5))
        events, cached = [], case in ("log_cached", "log_printk", "ocp_ok", "alarm_ok")
        def hook(machine, address, _size, _unused):
            nonlocal cached
            if address not in calls:
                return
            name = calls[address]
            x = [machine.reg_read(r) for r in (a.UC_ARM64_REG_X0, a.UC_ARM64_REG_X1,
                                                a.UC_ARM64_REG_X2, a.UC_ARM64_REG_X3,
                                                a.UC_ARM64_REG_X4)]
            result = 0
            if name == "nvmem_cell_read":
                events.append([name, x[0] == buf])
                w64(x[1], 3 if case == "read_short" else 4)
                result = -5 if case in ("read_error", "ocp_error", "alarm_error") else buf
            elif name == "kfree":
                events.append([name, x[0] == buf])
            elif name == "idr_find":
                events.append([name, x[0] == dev + 8, x[1]])
                result = rdev if cached else 0
            elif name == "scnprintf":
                events.append([name, x[1], x[3]])
                value = ("periph-%03x" % x[3]).encode() + b"\0"
                uc.mem_write(x[0], value)
                result = len(value) - 1
            elif name == "regulator_get_optional":
                events.append([name, x[0] == pdev, cstring(x[1])])
                result = -517 if case == "log_defer" else -19 if case == "log_missing" else reg
            elif name == "regulator_put":
                events.append([name, x[0] == reg])
            elif name == "idr_alloc":
                events.append([name, x[0] == dev + 8, x[1] == rdev, x[2], x[3]])
                result = -12 if case == "log_idr_error" else x[2]
                cached = result >= 0
            elif name == "___ratelimit":
                events.append([name])
                result = int(case == "log_printk")
            elif name == "ipc_log_string":
                events.append([name, cstring(x[1])])
            elif name == "_printk":
                events.append([name, cstring(x[0])])
            elif name == "_dev_err":
                events.append([name, cstring(x[1])])
            elif name == "regulator_notifier_call_chain":
                events.append([name, x[0] == rdev, x[1]])
            elif name == "ipc_log_context_destroy":
                events.append([name, x[0] in (buf + 0x100, buf + 0x200)])
            elif name == "idr_destroy":
                events.append([name, x[0] == dev + 8])
            else:
                raise ValueError("Unexpected call " + name)
            machine.reg_write(a.UC_ARM64_REG_X0, result & 0xffffffffffffffff)
            machine.reg_write(a.UC_ARM64_REG_PC, address + 4)
        uc.hook_add(UC_HOOK_CODE, hook)
        if case.startswith("read_"):
            fn = "ocp_notifier_read_entry"
            args = [dev, info, 1 if case in ("read_second", "read_short") else
                    2 if case == "read_index" else 0, entry]
        elif case.startswith("log_"):
            fn, args = "ocp_notifier_log_event", [dev, info, entry, label]
        elif case.startswith("ocp_"):
            fn, args = "ocp_notifier_handler", [1, dev]
        elif case.startswith("alarm_"):
            fn, args = "alarm_notifier_handler", [1, dev]
        else:
            fn, args = "ocp_notifier_remove", [pdev]
        for reg_id, val in zip((a.UC_ARM64_REG_X0, a.UC_ARM64_REG_X1, a.UC_ARM64_REG_X2,
                                a.UC_ARM64_REG_X3), args):
            uc.reg_write(reg_id, val)
        uc.reg_write(a.UC_ARM64_REG_SP, 0x2f0000)
        uc.reg_write(a.UC_ARM64_REG_X30, 0x400000)
        uc.emu_start(symbol(fn), 0x400000, count=10000)
        ret = uc.reg_read(a.UC_ARM64_REG_W0)
        if ret & 0x80000000:
            ret -= 1 << 32
        return {"return": None if case == "remove" else ret,
                "entry": bytes(uc.mem_read(entry, 3)).hex(), "events": events}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    results = []
    for case in CASES:
        old, new = (exercise(path, case) for path in (args.stock, args.candidate))
        results.append({"case": case, "match": old == new, "stock": old, "candidate": new})
    expected = [0, 0, -22, -22, -5, 0, 0, 0, -517, 0, -12, 0, 1, 1, 1, 1, 1, None]
    passed = all(r["match"] and r["stock"]["return"] == e for r, e in zip(results, expected))
    passed &= results[0]["stock"]["entry"] == "340a05"
    passed &= results[1]["stock"]["entry"] == "780b02"
    events = {r["case"]: r["stock"]["events"] for r in results}
    notifications = lambda case: [e for e in events[case] if e[0] == "regulator_notifier_call_chain"]
    passed &= notifications("ocp_ok") == [["regulator_notifier_call_chain", True, 2]]
    passed &= notifications("alarm_ok") == [["regulator_notifier_call_chain", True, 1]]
    passed &= not notifications("ocp_zero") and not notifications("ocp_error") and not notifications("alarm_error")
    digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    print(json.dumps({"stock_sha256": digest(args.stock), "candidate_sha256": digest(args.candidate),
                      "match": passed, "case_count": len(results), "cases": results}, indent=2))
    if not passed:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
