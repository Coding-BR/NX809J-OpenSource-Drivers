#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare AW9620x chip identification and name writes on simulated ARM64."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import struct

from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm
from test_aw9620x_reg_read_all_val import (
    CODE, SERVICES, DATA, STACK, STOP, PRINT, STACK_FAIL, STOCK_SHA, extract,
)

VALID = {0x20226203: b'AW96203\0', 0x20226205: b'AW96205\0', 0x20226208: b'AW96208\0'}
NAME = 0x2a1


def run(code, chip, status):
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for loc, size in ((CODE, 0x1000), (SERVICES, 0x1000), (DATA, 0x4000),
                      (STACK, 0x4000), (STOP, 0x1000)):
        uc.mem_map(loc, size)
    uc.mem_write(CODE, code)
    for loc in (SERVICES, PRINT, STACK_FAIL):
        uc.mem_write(loc, struct.pack('<I', 0xd65f03c0))
    task, dev = DATA + 0x1000, DATA + 0x2000
    uc.mem_write(task + 0x710, struct.pack('<Q', 0x12345678))
    uc.mem_write(dev + NAME, b'\xa5' * 30)
    uc.reg_write(arm.UC_ARM64_REG_X0, dev)
    uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
    uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
    reads = []

    def hook(machine, pc, size, unused):
        word = int.from_bytes(machine.mem_read(pc, 4), 'little')
        if word & ~31 == 0xd5384100:
            machine.reg_write(arm.UC_ARM64_REG_X0 + (word & 31), task)
            machine.reg_write(arm.UC_ARM64_REG_PC, pc + 4)
        elif pc == SERVICES:
            obj, reg, out = (machine.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
            if obj != dev:
                raise AssertionError('Unexpected device')
            reads.append(reg & 0xffff)
            if status >= 0:
                machine.mem_write(out, struct.pack('<I', chip))
            machine.reg_write(arm.UC_ARM64_REG_X0, status & 0xffffffff)
        elif pc == PRINT:
            machine.reg_write(arm.UC_ARM64_REG_X0, 0)
        elif pc == STACK_FAIL:
            raise AssertionError('Stack check failed')

    uc.hook_add(UC_HOOK_CODE, hook)
    uc.emu_start(CODE, STOP, count=5000)
    if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
        raise AssertionError('Function did not return')
    return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, reads,
            bytes(uc.mem_read(dev + NAME, 30)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate', 'output'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    if hashlib.sha256(a.stock.read_bytes()).hexdigest() != STOCK_SHA:
        raise SystemExit('Unexpected stock module')
    codes = [extract(path, 'aw9620x_read_chipid', ('aw9620x_i2c_read',))
             for path in (a.stock, a.candidate)]
    rng = random.Random(9628)
    chips = list(VALID) + [0, 0xffffffff] + [rng.getrandbits(32) for _ in range(128)]
    count = 0
    for chip in chips:
        for status in (-5, -1, 0, 1):
            old, new = (run(code, chip, status) for code in codes)
            name = VALID.get(chip, b'') if status >= 0 else b''
            expected_ret = 0 if status >= 0 and chip in VALID else (-2 if status >= 0 else -1)
            expected_name = name + b'\xa5' * (30 - len(name))
            expected = (expected_ret & 0xffffffff, [0xff00], expected_name)
            if old != new or new != expected:
                raise AssertionError((chip, status, old, new, expected))
            count += 1
    a.output.write_text(json.dumps({'stock_sha256': STOCK_SHA,
        'candidate_sha256': hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
        'cases': count, 'match': True, 'scope': 'Chip ID return and name buffer only. I2C '
        'and logs simulated; no physical sensor tested.'}, indent=2) + '\n')


if __name__ == '__main__':
    main()
