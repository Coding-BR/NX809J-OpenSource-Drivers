#!/usr/bin/env python3
"""Compare the host encoder with the identified stock ARM64 write routine.

Requires unicorn, pyelftools and gcc. No device access or module loading.
Kernel calls are stubbed and the observed private structure is modeled.
"""
import argparse
import ctypes
import hashlib
from pathlib import Path
import random
import struct
import subprocess
import tempfile

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm64_const import (
    UC_ARM64_REG_SP, UC_ARM64_REG_X0, UC_ARM64_REG_X1,
    UC_ARM64_REG_X2, UC_ARM64_REG_LR, UC_ARM64_REG_PC,
)

STOCK_SHA256 = "b7a70d47bbdad67e184f968808b2c448172fc1ff16bb22e80b9beaa08d9641a1"
ROOT = Path(__file__).resolve().parents[2]
BASE, STACK, DATA, FILE = 0x100000, 0x200000, 0x300000, 0x400000
USER, COPY, TASK, STOP = 0x500000, 0x600000, 0x700000, 0x800000


def run(code, calls, pulses, speed):
    cpu = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for address, size in [(BASE, 0x10000), (STACK, 0x10000), (DATA, 0x20000),
                          (FILE, 0x1000), (USER, 0x40000), (COPY, 0x40000),
                          (TASK, 0x1000), (STOP, 0x1000)]:
        cpu.mem_map(address, size)

    # Replace pointer authentication instructions for this emulated entry point.
    patched = bytearray(code)
    for offset in (0x4, 0xd8):
        patched[offset:offset + 4] = bytes.fromhex("1f2003d5")
    cpu.mem_write(BASE, bytes(patched))
    cpu.mem_write(FILE + 0x20, struct.pack("<Q", DATA))
    cpu.mem_write(DATA + 0x13884, struct.pack("<HHI", 31, 0, speed))
    cpu.mem_write(DATA + 0x13890, struct.pack("<Q", 0x1234))
    cpu.mem_write(TASK + 0x710, struct.pack("<Q", 0x12345678))
    raw = struct.pack("<" + "I" * len(pulses), *pulses)
    if raw:
        cpu.mem_write(USER, raw)
    for register, value in [(UC_ARM64_REG_SP, STACK + 0xf000),
                            (UC_ARM64_REG_X0, FILE), (UC_ARM64_REG_X1, USER),
                            (UC_ARM64_REG_X2, len(raw)), (UC_ARM64_REG_LR, STOP)]:
        cpu.reg_write(register, value)

    result = {"sync": 0, "words": b"", "speed": None, "len": None}

    def hook(machine, address, size, unused):
        offset = address - BASE
        instruction = int.from_bytes(machine.mem_read(address, 4), "little")
        if instruction & 0xffffffe0 == 0xd5384100:  # mrs Xt, SP_EL0
            machine.reg_write(UC_ARM64_REG_X0 + (instruction & 31), TASK)
            machine.reg_write(UC_ARM64_REG_PC, address + 4)
            return
        if offset not in calls:
            return
        name = calls[offset]
        ret = 0
        if name == "memdup_user":
            source = machine.reg_read(UC_ARM64_REG_X0)
            length = machine.reg_read(UC_ARM64_REG_X1)
            if length:
                machine.mem_write(COPY, bytes(machine.mem_read(source, length)))
            ret = COPY
        elif name == "spi_sync":
            sp = machine.reg_read(UC_ARM64_REG_SP)
            length = struct.unpack("<I", machine.mem_read(sp + 0x10, 4))[0]
            if length > 80000:
                raise RuntimeError("unexpected transfer length")
            result["len"] = length
            result["speed"] = struct.unpack("<I", machine.mem_read(sp + 0x58, 4))[0]
            result["words"] = bytes(machine.mem_read(DATA + 4, length))
            result["sync"] += 1
        elif name not in ("_printk", "mutex_lock", "mutex_unlock", "kfree", "_dev_err"):
            raise RuntimeError(f"unexpected kernel call {name}")
        machine.reg_write(UC_ARM64_REG_X0, ret)
        machine.reg_write(UC_ARM64_REG_PC, address + 4)

    cpu.hook_add(UC_HOOK_CODE, hook)
    cpu.emu_start(BASE + 4, STOP, count=3000000)
    if cpu.reg_read(UC_ARM64_REG_PC) != STOP:
        raise RuntimeError("instruction limit reached")
    value = cpu.reg_read(UC_ARM64_REG_X0)
    result["ret"] = value if value < 1 << 63 else value - (1 << 64)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--random-cases", type=int, default=80)
    args = parser.parse_args()
    if hashlib.sha256(args.stock.read_bytes()).hexdigest() != STOCK_SHA256:
        parser.error("stock SHA-256 does not match the analyzed module")
    if not 0 <= args.random_cases <= 1000:
        parser.error("--random-cases must be between 0 and 1000")

    with args.stock.open("rb") as source:
        elf = ELFFile(source)
        code = elf.get_section_by_name(".text").data()
        relocations = elf.get_section_by_name(".rela.text")
        symbols = elf.get_section(relocations["sh_link"])
        calls = {r["r_offset"]: symbols.get_symbol(r["r_info_sym"]).name
                 for r in relocations.iter_relocations() if r["r_info_type"] == 283}

    rng = random.Random(809)
    cases = [([], 608000), ([0], 608000), ([1, 1], 608000),
             ([13, 26, 39, 52], 608000), ([1000, 1000], 608000),
             ([0, 1000, 0, 1000], 608000), ([2000000], 608000),
             ([1052600], 608000), ([1052700], 608000)]
    for _ in range(args.random_cases):
        speed = rng.choice([16000, 320000, 560000, 608000, 800000, 1000000])
        cases.append(([rng.randrange(0, 3000) for _ in range(rng.randrange(1, 12))], speed))

    with tempfile.TemporaryDirectory() as tmp:
        library = str(Path(tmp) / "encode.so")
        subprocess.run(["gcc", "-std=gnu11", "-O2", "-shared", "-fPIC",
                        str(ROOT / "drivers/zte_ir/tests/encode_bridge.c"), "-o", library],
                       check=True)
        bridge = ctypes.CDLL(library).zte_ir_host_encode
        bridge.argtypes = [ctypes.POINTER(ctypes.c_uint32), ctypes.c_size_t,
                           ctypes.c_uint32, ctypes.POINTER(ctypes.c_uint16),
                           ctypes.POINTER(ctypes.c_size_t)]
        bridge.restype = ctypes.c_int
        output = (ctypes.c_uint16 * 40000)()
        for index, (pulses, speed) in enumerate(cases):
            reference = run(code, calls, pulses, speed)
            inputs = (ctypes.c_uint32 * max(1, len(pulses)))(*pulses)
            words = ctypes.c_size_t()
            status = bridge(inputs, len(pulses), speed, output, ctypes.byref(words))
            encoded = ctypes.string_at(output, words.value * 2) if status == 0 else b""
            expected_status = 0 if reference["ret"] >= 0 else reference["ret"]
            if (status != expected_status or
                (status == 0 and (reference["sync"] != 1 or
                 reference["speed"] != speed or reference["words"] != encoded)) or
                (status != 0 and reference["sync"] != 0)):
                raise SystemExit(f"FAIL case {index}: speed={speed}, pulses={pulses}, "
                                 f"stock={expected_status}, candidate={status}, "
                                 f"words={words.value}, stock_bytes={reference['len']}")
    print(f"PASS {len(cases)} stock ARM64 / host encoder cases")


if __name__ == "__main__":
    main()
