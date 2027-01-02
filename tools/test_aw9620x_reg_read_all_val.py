#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare AW9620x register-read setup and close with mocked I2C."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm

CODE, SERVICES, DATA, STACK, STOP = 0x100000, 0x200000, 0x300000, 0x400000, 0x500000
STOCK_SHA = "3211fdc4b97aabe3c0db8f06f3ec07da8c3c382a6273412adb089940e9d4b532"
NAMES = ("aw9620x_i2c_write", "aw9620x_reg_read_val")
PRINT, STACK_FAIL = SERVICES + 64, SERVICES + 80


def extract(path, function="aw9620x_reg_read_all_val", names=NAMES, external=None, optional_names=()):
    external = external or {}
    with path.open("rb") as f:
        elf = ELFFile(f)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64")
        symbols = elf.get_section_by_name(".symtab")
        sym = symbols.get_symbol_by_name(function)[0]
        idx, start, size = sym["st_shndx"], sym["st_value"], sym["st_size"]
        code = bytearray(elf.get_section(idx).data()[start:start + size])
        targets = {symbols.get_symbol_by_name(name)[0]["st_value"]: SERVICES + i * 16
                   for i, name in enumerate((*names, *optional_names))}
        patched = set()
        for pos in range(0, size - 3, 4):
            word, = struct.unpack_from("<I", code, pos)
            if word >> 26 != 0x25:
                continue
            imm = word & 0x3ffffff
            if imm & (1 << 25):
                imm -= 1 << 26
            target = targets.get(start + pos + imm * 4)
            if target is not None:
                delta = (target - CODE - pos) >> 2
                struct.pack_into("<I", code, pos, 0x94000000 | (delta & 0x3ffffff))
                patched.add(target)
        for rels in elf.iter_sections():
            if rels["sh_type"] != "SHT_RELA" or rels["sh_info"] != idx:
                continue
            table = elf.get_section(rels["sh_link"])
            for rel in rels.iter_relocations():
                pos = rel["r_offset"] - start
                if not 0 <= pos < size or rel["r_info_type"] != 283:
                    continue
                name = table.get_symbol(rel["r_info_sym"]).name
                if name == "_dev_printk":
                    target = PRINT
                elif name == "__stack_chk_fail":
                    target = STACK_FAIL
                elif name in external:
                    target = external[name]
                elif name in names:
                    target = SERVICES + names.index(name) * 16
                    patched.add(target)
                else:
                    raise ValueError("Unexpected call relocation: " + name)
                delta = (target - CODE - pos) >> 2
                struct.pack_into("<I", code, pos, 0x94000000 | (delta & 0x3ffffff))
        if not set(SERVICES + i * 16 for i in range(len(names))) <= patched:
            raise ValueError("Could not isolate I2C services")
        return bytes(code)


def run(code, addr, value, fail_at):
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for loc, size in ((CODE, 0x1000), (SERVICES, 0x1000), (DATA, 0x4000),
                      (STACK, 0x4000), (STOP, 0x1000)):
        uc.mem_map(loc, size)
    uc.mem_write(CODE, code)
    for loc in (SERVICES, SERVICES + 16, PRINT, STACK_FAIL):
        uc.mem_write(loc, struct.pack("<I", 0xd65f03c0))
    task, dev, output = DATA + 0x1000, DATA + 0x2000, DATA + 0x3000
    uc.mem_write(task + 0x710, struct.pack("<Q", 0x12345678))
    uc.mem_write(output, struct.pack("<I", 0xdeadbeef))
    for i, v in enumerate((dev, output, addr)):
        uc.reg_write(arm.UC_ARM64_REG_X0 + i, v)
    uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
    uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
    events = []

    def hook(machine, pc, size, unused):
        word = int.from_bytes(machine.mem_read(pc, 4), "little")
        if word & ~31 == 0xd5384100:
            machine.reg_write(arm.UC_ARM64_REG_X0 + (word & 31), task)
            machine.reg_write(arm.UC_ARM64_REG_PC, pc + 4)
        elif pc in (SERVICES, SERVICES + 16):
            a, b, c = (machine.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
            if a != dev:
                raise AssertionError("Unexpected device")
            if pc == SERVICES:
                events.append(["write", b & 0xffff, c & 0xffffffff])
            else:
                if b != output:
                    raise AssertionError("Unexpected output pointer")
                events.append(["read", c & 0xffff])
                if len(events) != fail_at:
                    machine.mem_write(b, struct.pack("<I", value))
            result = -5 if len(events) == fail_at else 0
            machine.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffff)
        elif pc == PRINT:
            machine.reg_write(arm.UC_ARM64_REG_X0, 0)
        elif pc == STACK_FAIL:
            raise AssertionError("Stack check failed")

    uc.hook_add(UC_HOOK_CODE, hook)
    uc.emu_start(CODE, STOP, count=1000)
    if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
        raise AssertionError("Function did not return")
    result = uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff
    return {"return": result - (1 << 32) if result & (1 << 31) else result,
            "events": events, "output": int.from_bytes(uc.mem_read(output, 4), "little")}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    if hashlib.sha256(a.stock.read_bytes()).hexdigest() != STOCK_SHA:
        raise SystemExit("Unexpected stock module")
    old, new = extract(a.stock), extract(a.candidate)
    rng = random.Random(9621)
    cases = []
    for addr, value in [(0, 0), (0xffff, 0xffffffff)] + [
            (rng.getrandbits(16), rng.getrandbits(32)) for _ in range(62)]:
        for fail in range(5):
            before, after = run(old, addr, value, fail), run(new, addr, value, fail)
            events = [["write", 0xff20, 0x3c00f191], ["write", 0x4820, 4],
                      ["read", addr], ["write", 0xff20, 0x3c00f011]]
            expected = {"return": -1 if fail else 0, "events": events[:fail] if fail else events,
                        "output": 0xdeadbeef if fail in (1, 2, 3) else value}
            if before != after or after != expected:
                raise AssertionError(f"Register read mismatch: {before=} {after=} {expected=}")
            cases.append([addr, value, fail])
    report = {"stock_sha256": STOCK_SHA,
              "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              "compared_cases": len(cases),
              "case_inputs_sha256": hashlib.sha256(json.dumps(cases).encode()).hexdigest(),
              "scope": "I2C and log services simulated. Failure paths follow stock, including no close after an earlier failure."}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
