#!/usr/bin/env python3
"""Compare PCIe PDC callbacks against synthetic memory and MMIO only."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn import arm64_const as a

MAPS = {
    "sun": [(103, 64, 10)],
    "pineapple": [(95, 67, 10), (98, 50, 11)],
    "cliffs": [(118, 95, 10)],
    "canoe": [(103, 63, 10)],
    "alor": [(103, 63, 10)],
}
TYPES = {1: 6, 2: 2, 3: 7, 4: 4, 8: 0}
CASES = [("unprobed", 0, 0, False), ("no_resource", 0, 0, False), ("no_match", 0, 0, False),
         ("error_resource", 0, 0, False)]
for soc, entries in MAPS.items():
    for gpio, _, _ in entries:
        for typ in (*TYPES, 0, 5, 16):
            for enable in (False, True):
                CASES.append((soc, gpio, typ, enable))
    CASES.append((soc, 999, 1, True))

def exercise(path, case):
    soc, gpio, typ, enable = case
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
        relevant = [elf.get_section_index(n) for n in (".text", ".rodata", ".bss")]
        for i in relevant:
            map_section(i)
        for rs in elf.iter_sections():
            if rs["sh_type"] != "SHT_RELA" or rs["sh_info"] not in relevant:
                continue
            target_section = rs["sh_info"]
            table = elf.get_section(rs["sh_link"])
            for r in rs.iter_relocations():
                loc = base(target_section) + r["r_offset"]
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
                if kind == 257:
                    uc.mem_write(loc, struct.pack("<Q", target))
                    continue
                word = struct.unpack("<I", uc.mem_read(loc, 4))[0]
                if kind == 275:
                    delta = ((target & ~4095) - (loc & ~4095)) >> 12
                    word = (word & ~((3 << 29) | (0x7ffff << 5))) | ((delta & 3) << 29) | (((delta >> 2) & 0x7ffff) << 5)
                elif kind == 277:
                    word = (word & ~(0xfff << 10)) | ((target & 0xfff) << 10)
                elif kind == 286:
                    word = (word & ~(0xfff << 10)) | (((target & 0xfff) >> 3) << 10)
                else:
                    raise ValueError("Unexpected relocation " + str(kind))
                uc.mem_write(loc, struct.pack("<I", word))
        uc.mem_map(0x200000, 0x100000)
        mmio, pdev = 0x500000, 0x210000
        uc.mem_map(mmio, 0x10000)
        events = []
        lock = symbol("pdc_lock")
        def hook(machine, address, _size, _unused):
            if bytes(machine.mem_read(address, 4)) == bytes.fromhex("000021d4"):
                events.append(["warn_on"])
                machine.reg_write(a.UC_ARM64_REG_PC, address + 4)
                return
            if address not in calls:
                return
            name = calls[address]
            x0, x1, x2 = [machine.reg_read(r) for r in
                           (a.UC_ARM64_REG_X0, a.UC_ARM64_REG_X1, a.UC_ARM64_REG_X2)]
            result = 0
            if name == "devm_platform_ioremap_resource":
                events.append([name, x0 == pdev, x1])
                result = (0 if soc == "no_resource" else
                          -12 if soc == "error_resource" else mmio)
            elif name == "of_device_get_match_data":
                events.append([name, x0 == pdev + 0x10])
                result = (0 if soc == "no_match" else
                          symbol(("sun" if soc == "error_resource" else soc) + "_pdc_match_data"))
            elif name == "_raw_spin_lock_irqsave":
                events.append([name, x0 == lock])
                result = 0x80
            elif name == "_raw_spin_unlock_irqrestore":
                events.append([name, x0 == lock, x1])
            elif name in ("log_write_mmio", "log_post_write_mmio"):
                events.append([name, x0, x1, x2 - mmio])
            else:
                raise ValueError("Unexpected call " + name)
            machine.reg_write(a.UC_ARM64_REG_X0, result)
            machine.reg_write(a.UC_ARM64_REG_PC, address + 4)
        def write_hook(_machine, _access, address, size, value, _unused):
            if mmio <= address < mmio + 0x10000:
                events.append(["mmio_write", address - mmio, size, value])
        uc.hook_add(UC_HOOK_CODE, hook)
        uc.hook_add(UC_HOOK_MEM_WRITE, write_hook)
        def run(name, args):
            for reg, val in zip((a.UC_ARM64_REG_X0, a.UC_ARM64_REG_X1, a.UC_ARM64_REG_X2), args):
                uc.reg_write(reg, val)
            uc.reg_write(a.UC_ARM64_REG_SP, 0x2f0000)
            uc.reg_write(a.UC_ARM64_REG_X30, 0x400000)
            uc.emu_start(symbol(name), 0x400000, count=10000)
            ret = uc.reg_read(a.UC_ARM64_REG_W0)
            return ret - (1 << 32) if ret & (1 << 31) else ret
        probe = None if soc == "unprobed" else run("qcom_pcie_pdc_probe", [pdev])
        cfg = run("pcie_pdc_cfg_irq", [gpio, typ, int(enable)]) if soc in MAPS or soc == "unprobed" else None
        return {"probe": probe, "config": cfg, "events": events}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    results = []
    for case in CASES:
        old, new = (exercise(path, case) for path in (args.stock, args.candidate))
        soc, gpio, typ, enable = case
        expected = (-19 if soc == "unprobed" else
                    -22 if gpio == 999 or typ not in TYPES else 0) if soc in MAPS or soc == "unprobed" else None
        passed = old == new and old["config"] == expected
        if soc in ("no_resource", "no_match", "error_resource"):
            passed &= old["probe"] == {"no_resource": -6, "no_match": -22,
                                       "error_resource": 0}[soc]
        elif soc in MAPS:
            passed &= old["probe"] == 0
        if soc in MAPS and expected == 0:
            index, (_, mux, irq) = next((i, entry) for i, entry in enumerate(MAPS[soc]) if entry[0] == gpio)
            offset = 0x4900 if soc in ("pineapple", "cliffs") else 0x4800
            writes = [e for e in old["events"] if e[0] == "mmio_write"]
            passed &= writes == [["mmio_write", offset + index * 0x14, 4, mux if enable else 0],
                                 ["mmio_write", 0x110 + irq * 4, 4, TYPES[typ] | (8 if enable else 0)]]
        results.append({"case": list(case), "match": passed, "stock": old, "candidate": new})
    digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    passed = all(r["match"] for r in results)
    print(json.dumps({"stock_sha256": digest(args.stock), "candidate_sha256": digest(args.candidate),
                      "match": passed, "case_count": len(results), "cases": results}, indent=2))
    if not passed:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
