#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare three isolated haptic functions with mocked I2C writes."""
import argparse
import hashlib
from functools import lru_cache
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm

CODE, STUB, DATA, STACK, STOP = 0x100000, 0x200000, 0x300000, 0x400000, 0x500000
FUNCTIONS = ("aw8693x_auto_bst_enable", "aw8693x_vbat_mode_config", "aw8693x_set_ram_addr")


@lru_cache(maxsize=512)
def extract(path, name, allow_log=False):
    with path.open("rb") as f:
        elf = ELFFile(f)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64")
        tab = elf.get_section_by_name(".symtab")
        sym = next(s for s in tab.iter_symbols() if s.name == name)
        idx, start, size = sym["st_shndx"], sym["st_value"], sym["st_size"]
        code = bytearray(elf.get_section(idx).data()[start:start + size])
        calls = []
        for section in elf.iter_sections():
            if section["sh_type"] != "SHT_RELA" or section["sh_info"] != idx:
                continue
            table = elf.get_section(section["sh_link"])
            for rel in section.iter_relocations():
                pos = rel["r_offset"] - start
                if not 0 <= pos < size:
                    continue
                symbol = table.get_symbol(rel["r_info_sym"])
                kind = rel["r_info_type"]
                if allow_log and kind in (275, 277) and isinstance(symbol["st_shndx"], int):
                    if elf.get_section(symbol["st_shndx"]).name != ".rodata.str1.1":
                        raise ValueError("Unexpected data reference in isolated function")
                    # Log strings are not evaluated by the simulated printk.
                    target_addr = DATA + 0x800
                    word, = struct.unpack_from("<I", code, pos)
                    if kind == 275:
                        delta = (target_addr >> 12) - ((CODE + pos) >> 12)
                        word = (word & ~0x60ffffe0) | ((delta & 3) << 29) | (((delta >> 2) & 0x7ffff) << 5)
                    else:
                        word = (word & ~0x003ffc00) | ((target_addr & 4095) << 10)
                    struct.pack_into("<I", code, pos, word)
                    continue
                if kind != 283 or rel["r_addend"]:
                    raise ValueError("Unexpected relocation in isolated function")
                target = symbol.name
                allowed = ("i2c_w_bits", "i2c_w_bytes", "i2c_r_bytes", "__stack_chk_fail")
                if allow_log:
                    allowed += ("_printk", "usleep_range_state")
                if target not in allowed:
                    raise ValueError("Unexpected call: " + target)
                calls.append((pos, target))
        return bytes(code), tuple(calls)


def run(path, name, value, auto_offset, ram_offset):
    code, calls = extract(path, name)
    code = bytearray(code)
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for address, size in ((CODE, 0x1000), (STUB, 0x1000), (DATA, 0x2000),
                          (STACK, 0x4000), (STOP, 0x1000)):
        uc.mem_map(address, size)
    services = sorted({target for _, target in calls})
    addresses = {target: STUB + 16 * i for i, target in enumerate(services)}
    for pos, target in calls:
        word, = struct.unpack_from("<I", code, pos)
        delta = (addresses[target] - (CODE + pos)) >> 2
        struct.pack_into("<I", code, pos, (word & 0xfc000000) | (delta & 0x3ffffff))
    uc.mem_write(CODE, bytes(code))
    for addr in addresses.values():
        uc.mem_write(addr, struct.pack("<I", 0xd65f03c0))
    uc.mem_write(DATA + ram_offset, struct.pack("<I", value & 0xffff))
    uc.reg_write(arm.UC_ARM64_REG_SP_EL0, DATA + 0x1000)
    uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
    uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
    uc.reg_write(arm.UC_ARM64_REG_X0, DATA)
    uc.reg_write(arm.UC_ARM64_REG_X1, value)
    events = []
    names = {addr: target for target, addr in addresses.items()}

    def service(machine, pc, size, context):
        target = names[pc]
        regs = [machine.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(4)]
        if target == "__stack_chk_fail":
            raise AssertionError("Stack check failed")
        if regs[0] != DATA:
            raise AssertionError("Unexpected device argument")
        if target == "i2c_w_bits":
            events.append([target, regs[1] & 255, regs[2] & 255, regs[3] & 255])
        elif target == "i2c_w_bytes":
            if regs[3] > 32:
                raise AssertionError("Unexpected transfer length")
            events.append([target, regs[1] & 255, bytes(machine.mem_read(regs[2], regs[3])).hex()])

    uc.hook_add(UC_HOOK_CODE, service, begin=STUB, end=STUB + 0xfff)
    uc.emu_start(CODE, STOP, count=1000)
    if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
        raise AssertionError("Function did not return")
    return {"events": events, "auto_boost_byte": bytes(uc.mem_read(DATA + auto_offset, 1))[0]}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "layout", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    layout = json.loads(a.layout.read_text())
    for key, path in (("stock_sha256", a.stock), ("candidate_sha256", a.candidate)):
        if layout[key] != hashlib.sha256(path.read_bytes()).hexdigest():
            raise SystemExit("Layout evidence does not match " + key)
    rows = {row["function"]: row["differences"] for row in layout["matches"]}
    auto = rows["aw8693x_auto_bst_enable"][0]
    ram = rows["aw8693x_set_ram_addr"][0]
    layouts = ((auto["stock_offset"], ram["stock_offset"]),
               (auto["candidate_offset"], ram["candidate_offset"]))
    rows = []
    for name in FUNCTIONS:
        for value in (0, 1, 2, 255, 0x1234):
            stock = run(a.stock, name, value, *layouts[0])
            candidate = run(a.candidate, name, value, *layouts[1])
            rows.append({"function": name, "input": value, "stock": stock, "candidate": candidate,
                         "events_match": stock["events"] == candidate["events"],
                         "state_match": stock["auto_boost_byte"] == candidate["auto_boost_byte"]})
    result = {"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
              "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              "cases": rows, "scope": "Isolated ARM64 functions with mocked I2C. Field offsets are "
              "hypotheses from the layout audit. No hardware, timing, or full-driver validation."}
    a.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
