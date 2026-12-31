#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare AW9620x masked writes with simulated I2C services."""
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
NAMES = ("aw9620x_i2c_read", "aw9620x_i2c_write")


def extract(path):
    with path.open("rb") as f:
        elf = ELFFile(f)
        if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
            raise ValueError("Expected little-endian AArch64")
        symbols = elf.get_section_by_name(".symtab")
        sym = symbols.get_symbol_by_name("aw9620x_i2c_write_bits")[0]
        idx, start, size = sym["st_shndx"], sym["st_value"], sym["st_size"]
        code = bytearray(elf.get_section(idx).data()[start:start + size])
        targets = {symbols.get_symbol_by_name(name)[0]["st_value"]: SERVICES + i * 16
                   for i, name in enumerate(NAMES)}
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
                if name == "__stack_chk_fail":
                    target = SERVICES + 32
                elif name in NAMES:
                    target = SERVICES + NAMES.index(name) * 16
                    patched.add(target)
                else:
                    raise ValueError("Unexpected call relocation: " + name)
                delta = (target - CODE - pos) >> 2
                struct.pack_into("<I", code, pos, 0x94000000 | (delta & 0x3ffffff))
        if patched != set(targets.values()):
            raise ValueError("Could not isolate both I2C calls")
        return bytes(code)


def run(code, reg, mask, data, value, read_result=0, write_result=0):
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for addr, size in ((CODE, 0x1000), (SERVICES, 0x1000), (DATA, 0x4000),
                       (STACK, 0x4000), (STOP, 0x1000)):
        uc.mem_map(addr, size)
    uc.mem_write(CODE, code)
    for addr in (SERVICES, SERVICES + 16, SERVICES + 32):
        uc.mem_write(addr, struct.pack("<I", 0xd65f03c0))
    task, device = DATA + 0x1000, DATA + 0x2000
    uc.mem_write(task + 0x710, struct.pack("<Q", 0x12345678))
    for i, v in enumerate((device, reg, mask, data)):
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
            target, address, arg = (machine.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
            if target != device or address != reg:
                raise AssertionError("Unexpected I2C target")
            if pc == SERVICES:
                events.append(["read", address])
                if not read_result:
                    machine.mem_write(arg, struct.pack("<I", value))
                result = read_result
            else:
                events.append(["write", address, arg & 0xffffffff])
                result = write_result
            machine.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffff)
        elif pc == SERVICES + 32:
            raise AssertionError("Stack check failed")

    uc.hook_add(UC_HOOK_CODE, hook)
    uc.emu_start(CODE, STOP, count=1000)
    if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
        raise AssertionError("Function did not return")
    result = uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff
    return {"return": result - (1 << 32) if result & (1 << 31) else result, "events": events}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    if hashlib.sha256(a.stock.read_bytes()).hexdigest() != STOCK_SHA:
        raise SystemExit("Unexpected stock module")
    old, new = extract(a.stock), extract(a.candidate)
    rng = random.Random(9620)
    cases = []
    inputs = [(0, 0, 0, 0), (0xffff, 0xffffffff, 0xffffffff, 0xffffffff)]
    inputs += [(rng.getrandbits(16), rng.getrandbits(32), rng.getrandbits(32),
                rng.getrandbits(32)) for _ in range(128)]
    for reg, mask, data, value in inputs:
        for write_result in (0, -1):
            before = run(old, reg, mask, data, value, write_result=write_result)
            after = run(new, reg, mask, data, value, write_result=write_result)
            expected = {"return": write_result, "events": [["read", reg],
                        ["write", reg, (value & mask) | data]]}
            if before != after or after != expected:
                raise AssertionError(f"Masked write mismatch: {before=} {after=} {expected=}")
            cases.append([reg, mask, data, value, write_result])
    failures = []
    for error in (-1, -5, -110):
        result = run(new, 0x1234, 0xffffffff, 1, 0, read_result=error)
        if result != {"return": error, "events": [["read", 0x1234]]}:
            raise AssertionError(f"Read failure guard mismatch: {result}")
        failures.append(error)
    report = {"stock_sha256": STOCK_SHA,
              "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              "compared_cases": len(cases), "case_inputs_sha256": hashlib.sha256(json.dumps(cases).encode()).hexdigest(),
              "candidate_read_failure_guards": failures,
              "scope": "I2C services simulated. Stock read failures are not compared because the read result is ignored."}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
