#!/usr/bin/env python3
"""Compare usb_phy_generic_register call arguments in AArch64 emulation.

Only this function is executed. Kernel calls are intercepted and the stack
canary is simulated. This is not a kernel or device test.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE, __version__ as unicorn_version
from unicorn import arm64_const as arm

def emulate(path):
    with open(path, "rb") as f:
        elf = ELFFile(f)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64")
        symtab = elf.get_section_by_name(".symtab")
        fn = next(s for s in symtab.iter_symbols() if s.name == "usb_phy_generic_register")
        section_idx, offset, size = fn["st_shndx"], fn["st_value"], fn["st_size"]
        section = elf.get_section(section_idx)
        base = lambda index: 0x1000000 + index * 0x100000
        uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        mapped = set()
        def map_section(index):
            if index in mapped:
                return
            s = elf.get_section(index)
            length = max(4096, (s["sh_size"] + 4095) & ~4095)
            if length > 0x100000:
                raise ValueError("Section too large for mapping")
            uc.mem_map(base(index), length)
            if s["sh_type"] != "SHT_NOBITS":
                uc.mem_write(base(index), s.data())
            mapped.add(index)
        map_section(section_idx)
        start = base(section_idx) + offset
        calls = {}
        for rels in elf.iter_sections():
            if rels["sh_type"] != "SHT_RELA" or rels["sh_info"] != section_idx:
                continue
            table = elf.get_section(rels["sh_link"])
            for rel in rels.iter_relocations():
                pos = rel["r_offset"]
                if not offset <= pos < offset + size:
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
                if kind == 275:  # ADR_PREL_PG_HI21
                    delta = ((target & ~4095) - (loc & ~4095)) >> 12
                    word = (word & ~((3 << 29) | (0x7ffff << 5))) | ((delta & 3) << 29) | (((delta >> 2) & 0x7ffff) << 5)
                elif kind == 277:  # ADD_ABS_LO12_NC
                    word = (word & ~(0xfff << 10)) | ((target & 0xfff) << 10)
                else:
                    raise ValueError("Unsupported relocation " + str(kind))
                uc.mem_write(loc, struct.pack("<I", word))
        uc.mem_map(0x400000, 0x2000)
        uc.mem_write(0x400000, b"\xa5" * 0x2000)
        uc.mem_map(0x500000, 0x1000)
        uc.mem_write(0x500710, struct.pack("<Q", 0x123456789abcdef0))
        uc.reg_write(arm.UC_ARM64_REG_SP, 0x401000)
        uc.reg_write(arm.UC_ARM64_REG_X30, 0x600000)
        observed = []
        def hook(machine, address, length, _):
            if address in calls:
                if calls[address] != "platform_device_register_full":
                    raise ValueError("Unexpected kernel call " + calls[address])
                ptr = machine.reg_read(arm.UC_ARM64_REG_X0)
                data = bytearray(machine.mem_read(ptr, 96))
                name_ptr = struct.unpack_from("<Q", data, 24)[0]
                name = bytearray()
                while (b := bytes(machine.mem_read(name_ptr + len(name), 1))) != b"\0":
                    if len(name) >= 128:
                        raise ValueError("Unterminated name")
                    name.extend(b)
                # Compare fields of platform_device_info, excluding ABI padding.
                fields = {"parent": (0, 8), "fwnode": (8, 8), "of_node_reused": (16, 1),
                          "id": (32, 4), "res": (40, 8), "num_res": (48, 4),
                          "data": (56, 8), "size_data": (64, 8), "dma_mask": (72, 8),
                          "properties": (80, 8), "android_kabi_reserve": (88, 8)}
                values = {key: data[start:start + size].hex() for key, (start, size) in fields.items()}
                observed.append({"name": name.decode(), "fields": values})
                machine.reg_write(arm.UC_ARM64_REG_X0, 0x1234)
                machine.reg_write(arm.UC_ARM64_REG_PC, address + 4)
                return
            word = struct.unpack("<I", machine.mem_read(address, 4))[0]
            if word & 0xffffffe0 == 0xd5384100:  # MRS Xt, SP_EL0
                reg = getattr(arm, "UC_ARM64_REG_X" + str(word & 31))
                machine.reg_write(reg, 0x500000)
                machine.reg_write(arm.UC_ARM64_REG_PC, address + 4)
            elif word in (0xd503233f, 0xd50323bf):  # PACIASP / AUTIASP
                machine.reg_write(arm.UC_ARM64_REG_PC, address + 4)
        uc.hook_add(UC_HOOK_CODE, hook)
        uc.emu_start(start, 0x600000, count=1000)
        if len(observed) != 1 or uc.reg_read(arm.UC_ARM64_REG_X0) != 0x1234:
            raise ValueError("Function did not return the simulated kernel result")
        return observed[0]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", required=True)
    p.add_argument("--candidate", required=True)
    args = p.parse_args()
    stock, candidate = emulate(args.stock), emulate(args.candidate)
    result = {"function": "usb_phy_generic_register", "stock": stock, "candidate": candidate,
              "stock_sha256": hashlib.sha256(Path(args.stock).read_bytes()).hexdigest(),
              "candidate_sha256": hashlib.sha256(Path(args.candidate).read_bytes()).hexdigest(),
              "unicorn_version": unicorn_version,
              "match": stock == candidate, "scope": "One simulated call; no kernel or device execution"}
    print(json.dumps(result, indent=2))
    if not result["match"]:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
