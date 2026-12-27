#!/usr/bin/env python3
"""Compare Glink ADC message handling and IIO reads using synthetic services."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as a

CASES = ["callback_ok", "callback_short", "callback_opcode", "raw", "processed",
         "mask_invalid", "write_error", "timeout", "status_error",
         "xlate_first", "xlate_second", "xlate_missing", "xlate_empty", "remove"]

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
            s = found[0]
            map_section(s["st_shndx"])
            return base(s["st_shndx"]) + s["st_value"]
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
        adc, indio, channel, packet, spec, output, pdev = [0x210000 + i*0x1000 for i in range(7)]
        def w64(addr, val):
            uc.mem_write(addr, struct.pack("<Q", val & 0xffffffffffffffff))
        def w32(addr, val):
            uc.mem_write(addr, struct.pack("<I", val & 0xffffffff))
        def r64(addr):
            return struct.unpack("<Q", uc.mem_read(addr, 8))[0]
        w64(adc, 0x1234)
        w64(adc + 8, pdev + 0x10)
        w64(indio + 0x410, adc)
        w64(indio + 0x3e0, channel)
        w32(indio + 0x3e8, 0 if case == "xlate_empty" else 2)
        w32(channel + 4, 0x12340102)
        w32(channel + 0xa0 + 4, 0x12340103)
        w64(spec + 0x10, 0x12340103 if case == "xlate_second" else
            0x999 if case == "xlate_missing" else 0x12340102)
        w64(pdev + 0xa8, adc)
        response = struct.pack("<9I", 32784, 1, 0x48 if case == "callback_opcode" else 0x49,
                               0x1234, 1, 2, 55, 77, 0x200 if case == "status_error" else 0)
        uc.mem_write(packet, response)
        events = []
        def hook(machine, address, _size, _unused):
            if address not in calls:
                return
            name = calls[address]
            x = [machine.reg_read(r) for r in (a.UC_ARM64_REG_X0, a.UC_ARM64_REG_X1, a.UC_ARM64_REG_X2)]
            result = 0
            if name in ("mutex_lock", "mutex_unlock"):
                events.append([name, x[0] == adc + 0x10])
            elif name == "pmic_glink_write":
                events.append([name, x[0] == 0x1234, x[2], bytes(uc.mem_read(x[1], x[2])).hex()])
                result = -5 if case == "write_error" else 0
            elif name == "wait_for_completion_timeout":
                events.append([name, x[0] == adc + 0x40, x[1]])
                if case != "timeout":
                    uc.mem_write(adc + 0x6c, response)
                    result = 1
            elif name == "complete":
                events.append([name, x[0] == adc + 0x40])
            elif name == "pmic_glink_unregister_client":
                events.append([name, x[0] == 0x1234])
            elif name == "_dev_err":
                events.append([name])
            else:
                raise ValueError("Unexpected call " + name)
            machine.reg_write(a.UC_ARM64_REG_X0, result & 0xffffffffffffffff)
            machine.reg_write(a.UC_ARM64_REG_PC, address + 4)
        uc.hook_add(UC_HOOK_CODE, hook)
        if case.startswith("callback_"):
            fn, args = "glink_adc_callback", [adc, packet, 35 if case == "callback_short" else 36]
        elif case.startswith("xlate_"):
            fn, args = "glink_adc_fwnode_xlate", [indio, spec]
        elif case == "remove":
            fn, args = "glink_adc_remove", [pdev]
        else:
            fn, args = "glink_adc_read_raw", [indio, channel, output, output + 4,
                                             2 if case == "mask_invalid" else 1 if case == "processed" else 0]
        for reg, value in zip((a.UC_ARM64_REG_X0, a.UC_ARM64_REG_X1, a.UC_ARM64_REG_X2,
                               a.UC_ARM64_REG_X3, a.UC_ARM64_REG_X4), args):
            uc.reg_write(reg, value)
        uc.reg_write(a.UC_ARM64_REG_SP, 0x2f0000)
        uc.reg_write(a.UC_ARM64_REG_X30, 0x400000)
        uc.emu_start(symbol(fn), 0x400000, count=10000)
        ret = uc.reg_read(a.UC_ARM64_REG_W0)
        if ret & 0x80000000:
            ret -= 1 << 32
        return {"return": None if case == "remove" else ret,
                "response": bytes(uc.mem_read(adc + 0x6c, 36)).hex(),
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
    expected = [0, 0, 0, 1, 1, -22, -5, -110, -5, 0, 1, -22, -22, None]
    passed = all(r["match"] and r["stock"]["return"] == e for r, e in zip(results, expected))
    passed &= results[3]["stock"]["output"] == 55 and results[4]["stock"]["output"] == 77
    passed &= results[0]["stock"]["events"] == [["complete", True]]
    passed &= results[1]["stock"]["events"] == [["_dev_err"]]
    digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    print(json.dumps({"stock_sha256": digest(args.stock), "candidate_sha256": digest(args.candidate),
                      "match": passed, "case_count": len(results), "cases": results}, indent=2))
    if not passed:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
