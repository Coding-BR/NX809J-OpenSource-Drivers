#!/usr/bin/env python3
"""Compare the sleep-state notifier with synthetic SMEM and counter values."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE, __version__ as unicorn_version
from unicorn import arm64_const as arm

CASES = [(event, present) for event in (0, 3, 4, 5) for present in (False, True)]


def emulate(path, event, present):
    with open(path, "rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64")
        syms = elf.get_section_by_name(".symtab")
        def symbol(name):
            found = syms.get_symbol_by_name(name)
            if not found:
                raise ValueError("Missing symbol " + name)
            return found[0]
        fn = symbol("sleepstate_pm_notifier")
        idx, offset, size = fn["st_shndx"], fn["st_value"], fn["st_size"]
        base = lambda i: 0x10000000 + i * 0x100000
        uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        mapped = set()
        def map_section(i):
            if i in mapped:
                return
            sec = elf.get_section(i)
            length = max(4096, (sec["sh_size"] + 4095) & ~4095)
            if length > 0x100000:
                raise ValueError("Section too large")
            uc.mem_map(base(i), length)
            if sec["sh_type"] != "SHT_NOBITS":
                uc.mem_write(base(i), sec.data())
            mapped.add(i)
        map_section(idx)
        calls = {}
        for rels in elf.iter_sections():
            if rels["sh_type"] != "SHT_RELA" or rels["sh_info"] != idx:
                continue
            table = elf.get_section(rels["sh_link"])
            for rel in rels.iter_relocations():
                pos = rel["r_offset"]
                if not offset <= pos < offset + size:
                    continue
                loc, sym = base(idx) + pos, table.get_symbol(rel["r_info_sym"])
                kind, target_idx = rel["r_info_type"], sym["st_shndx"]
                if target_idx == "SHN_UNDEF" and kind in (282, 283):
                    calls[loc] = sym.name
                    continue
                if not isinstance(target_idx, int):
                    raise ValueError("Unsupported relocation")
                map_section(target_idx)
                target = base(target_idx) + sym["st_value"] + rel["r_addend"]
                word = struct.unpack("<I", uc.mem_read(loc, 4))[0]
                if kind == 275:
                    delta = ((target & ~4095) - (loc & ~4095)) >> 12
                    word = (word & ~((3 << 29) | (0x7ffff << 5))) | ((delta & 3) << 29) | (((delta >> 2) & 0x7ffff) << 5)
                elif kind == 277:
                    word = (word & ~(0xfff << 10)) | ((target & 0xfff) << 10)
                elif kind == 286:
                    word = (word & ~(0xfff << 10)) | (((target & 0xfff) >> 3) << 10)
                else:
                    raise ValueError("Unsupported relocation " + str(kind))
                uc.mem_write(loc, struct.pack("<I", word))

        uc.mem_map(0x100000, 0x10000)
        uc.mem_map(0x200000, 0x4000)
        state_addr, record = 0x100000, 0x101000
        uc.mem_write(record, b"\xa5" * 32)
        for name, value in ((("state.0" if syms.get_symbol_by_name("state.0") else "power_state"),
                             record if present else 0),
                            (("state.1" if syms.get_symbol_by_name("state.1") else "state"), state_addr)):
            sym = symbol(name)
            i = sym["st_shndx"]
            map_section(i)
            uc.mem_write(base(i) + sym["st_value"], struct.pack("<Q", value))
        uc.reg_write(arm.UC_ARM64_REG_SP, 0x203000)
        uc.reg_write(arm.UC_ARM64_REG_X1, event)
        uc.reg_write(arm.UC_ARM64_REG_X30, 0x400000)
        events = []
        def hook(machine, address, _length, _):
            if address in calls:
                if calls[address] != "qcom_smem_state_update_bits":
                    raise ValueError("Unexpected call " + calls[address])
                args = [machine.reg_read(getattr(arm, "UC_ARM64_REG_X" + str(i))) for i in range(3)]
                events.append([args[0] == state_addr, args[1], args[2]])
                machine.reg_write(arm.UC_ARM64_REG_X0, 0)
                machine.reg_write(arm.UC_ARM64_REG_PC, address + 4)
                return
            word = struct.unpack("<I", machine.mem_read(address, 4))[0]
            if word & 0xffffffe0 == 0xd53be040:  # MRS Xt, CNTVCT_EL0
                machine.reg_write(getattr(arm, "UC_ARM64_REG_X" + str(word & 31)), 0x123456789abcdef0)
                machine.reg_write(arm.UC_ARM64_REG_PC, address + 4)
            elif word in (0xd503233f, 0xd50323bf):  # PACIASP / AUTIASP
                machine.reg_write(arm.UC_ARM64_REG_PC, address + 4)
        uc.hook_add(UC_HOOK_CODE, hook)
        uc.emu_start(base(idx) + offset, 0x400000, count=2000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != 0x400000:
            raise ValueError("Notifier did not return")
        return {"return": uc.reg_read(arm.UC_ARM64_REG_X0), "updates": events,
                "record": bytes(uc.mem_read(record, 32)).hex()}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    cases = {}
    for event, present in CASES:
        old = emulate(a.stock, event, present)
        new = emulate(a.candidate, event, present)
        expected_record = bytearray(b"\xa5" * 32)
        expected_updates = []
        if event in (3, 4):
            expected_updates = [[True, 4096, 0 if event == 3 else 4096]]
            if present:
                struct.pack_into("<I", expected_record, 8, 2 if event == 3 else 1)
                struct.pack_into("<Q", expected_record, 24 if event == 3 else 16, 0x123456789abcdef0)
        expected = {"return": 0, "updates": expected_updates, "record": expected_record.hex()}
        cases[f"{event}_{int(present)}"] = {"match": old == new == expected, "stock": old, "candidate": new}
    report = {"function": "sleepstate_pm_notifier", "unicorn_version": unicorn_version,
              "stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
              "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              "cases": cases, "match": all(v["match"] for v in cases.values()),
              "scope": "Synthetic shared record, clock and mocked SMEM updates only."}
    print(json.dumps(report, indent=2))
    if not report["match"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
