#!/usr/bin/env python3
"""Compare the LLCC EDAC IRQ handler against a local stock module in emulation.

Only the handler runs. Kernel calls are mocked and the provider layout is
synthetic, based on offsets read by the stock handler. No device is accessed.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE, __version__ as unicorn_version
from unicorn import arm64_const as arm

SCENARIOS = [
    ("no_banks", []),
    ("no_errors", [(0, 0, 0, 0)]),
    ("data_single", [(0, 1, 0, 0)]),
    ("tag_double", [(0, 0, 0, 2)]),
    ("mixed_banks", [(0, 2, 0, 1), (0, 1, 0, 2)]),
    ("read_failures", [(-5, 0, -5, 0), (0, 0, -5, 0)]),
]


def emulate(path, banks):
    with open(path, "rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64 ELF")
        symbols = elf.get_section_by_name(".symtab")
        handler = symbols.get_symbol_by_name("llcc_ecc_irq_handler")[0]
        dump = symbols.get_symbol_by_name("dump_syn_reg")[0]
        section_idx = handler["st_shndx"]
        start_offset, size = handler["st_value"], handler["st_size"]
        base = lambda idx: 0x10000000 + idx * 0x100000
        uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        mapped = set()

        def map_section(idx):
            if idx in mapped:
                return
            sec = elf.get_section(idx)
            length = max(4096, (sec["sh_size"] + 4095) & ~4095)
            if length > 0x100000:
                raise ValueError("Section exceeds mapping limit")
            uc.mem_map(base(idx), length)
            if sec["sh_type"] != "SHT_NOBITS":
                uc.mem_write(base(idx), sec.data())
            mapped.add(idx)

        map_section(section_idx)
        calls = {}
        for rels in elf.iter_sections():
            if rels["sh_type"] != "SHT_RELA" or rels["sh_info"] != section_idx:
                continue
            table = elf.get_section(rels["sh_link"])
            for rel in rels.iter_relocations():
                pos = rel["r_offset"]
                if not start_offset <= pos < start_offset + size:
                    continue
                loc = base(section_idx) + pos
                sym = table.get_symbol(rel["r_info_sym"])
                kind, idx = rel["r_info_type"], sym["st_shndx"]
                if idx == "SHN_UNDEF" and kind in (282, 283):
                    calls[loc] = sym.name
                    continue
                if not isinstance(idx, int):
                    raise ValueError("Unsupported relocation target " + sym.name)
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

        # Synthetic edac controller, device, LLCC data, bank array and offsets.
        uc.mem_map(0x100000, 0x10000)
        uc.mem_map(0x200000, 0x4000)
        uc.mem_map(0x300000, 0x1000)
        edev, dev, drv, maps, offsets = (0x100000 + i * 0x1000 for i in range(5))
        def put(addr, fmt, val):
            uc.mem_write(addr, struct.pack(fmt, val))
        put(edev + 0xc0, "<Q", dev)
        put(dev + 0x90, "<Q", drv)
        put(drv, "<Q", maps)
        put(drv + 0x20, "<Q", offsets)
        put(drv + 0x64, "<I", len(banks))
        put(offsets + 0x34, "<I", 0xabc)
        put(offsets + 0x14, "<I", 0xdef)
        for i in range(len(banks)):
            put(maps + 8 * i, "<Q", 0x105000 + i * 0x1000)
        put(0x300710, "<Q", 0x123456789abcdef0)
        uc.reg_write(arm.UC_ARM64_REG_SP, 0x203000)
        uc.reg_write(arm.UC_ARM64_REG_X1, edev)
        uc.reg_write(arm.UC_ARM64_REG_X30, 0x400000)
        events = []
        dump_addr = base(dump["st_shndx"]) + dump["st_value"]

        def cstring(addr):
            buf = bytearray()
            for _ in range(512):
                b = bytes(uc.mem_read(addr + len(buf), 1))
                if b == b"\0":
                    return buf.decode()
                buf.extend(b)
            raise ValueError("Unterminated log string")

        def hook(machine, address, _length, _):
            name = calls.get(address)
            word = struct.unpack("<I", machine.mem_read(address, 4))[0]
            if word & 0xfc000000 == 0x94000000 and not name:
                imm = word & 0x03ffffff
                target = address + ((imm - (1 << 26) if imm & (1 << 25) else imm) << 2)
                if target == dump_addr:
                    name = "dump_syn_reg"
                else:
                    raise ValueError("Unexpected internal call")
            if name:
                x = [machine.reg_read(getattr(arm, "UC_ARM64_REG_X" + str(i))) for i in range(3)]
                if name == "regmap_read":
                    bank = (x[0] - 0x105000) // 0x1000
                    if not 0 <= bank < len(banks) or x[1] not in (0xabc, 0xdef):
                        raise ValueError("Unexpected register read")
                    index = 0 if x[1] == 0xabc else 2
                    rc, value = banks[bank][index:index + 2]
                    events.append([name, bank, x[1], rc, value])
                    if rc == 0:
                        put(x[2], "<I", value)
                    result = rc
                elif name == "dump_syn_reg":
                    events.append([name, x[0] == edev, x[1], x[2]])
                    result = 0
                elif name == "_printk":
                    events.append([name, cstring(x[0])])
                    result = 0
                else:
                    raise ValueError("Unexpected kernel call " + name)
                machine.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)
                machine.reg_write(arm.UC_ARM64_REG_PC, address + 4)
            elif word & 0xffffffe0 == 0xd5384100:
                reg = getattr(arm, "UC_ARM64_REG_X" + str(word & 31))
                machine.reg_write(reg, 0x300000)
                machine.reg_write(arm.UC_ARM64_REG_PC, address + 4)
            elif word in (0xd503233f, 0xd50323bf):
                machine.reg_write(arm.UC_ARM64_REG_PC, address + 4)

        uc.hook_add(UC_HOOK_CODE, hook)
        uc.emu_start(base(section_idx) + start_offset, 0x400000, count=20000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != 0x400000:
            raise ValueError("Handler did not return")
        return {"return": uc.reg_read(arm.UC_ARM64_REG_X0), "events": events}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    cases = {}
    for name, banks in SCENARIOS:
        stock, candidate = emulate(a.stock, banks), emulate(a.candidate, banks)
        cases[name] = {"match": stock == candidate, "stock": stock, "candidate": candidate}
    report = {"function": "llcc_ecc_irq_handler", "unicorn_version": unicorn_version,
              "stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
              "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              "cases": cases, "match": all(x["match"] for x in cases.values()),
              "scope": "Synthetic LLCC data and mocked calls only. No kernel or hardware execution."}
    print(json.dumps(report, indent=2))
    if not report["match"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
