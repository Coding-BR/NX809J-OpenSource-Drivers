#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare AW9620x shutdown with simulated IRQ and I2C services on ARM64."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import random
import struct

from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm
from test_aw9620x_reg_read_all_val import (
    CODE, SERVICES, DATA, STACK, STOP, PRINT, STACK_FAIL, STOCK_SHA, extract,
)

DISABLE = SERVICES + 0x100
WRITE, READ = SERVICES, SERVICES + 16
NAMES = ('aw9620x_i2c_write', 'aw9620x_i2c_read')


def run(code, irq_state, irq, read_status, write_status, value):
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for loc, size in ((CODE, 0x1000), (SERVICES, 0x1000), (DATA, 0x4000),
                      (STACK, 0x4000), (STOP, 0x1000)):
        uc.mem_map(loc, size)
    uc.mem_write(CODE, code)
    for loc in (WRITE, READ, DISABLE, PRINT, STACK_FAIL):
        uc.mem_write(loc, struct.pack('<I', 0xd65f03c0))
    client, dev, task = DATA + 0x1000, DATA + 0x2000, DATA + 0x3000
    uc.mem_write(client + 0xb8, struct.pack('<Q', dev))
    uc.mem_write(dev + 5, bytes([irq_state]))
    uc.mem_write(dev + 0x1c, struct.pack('<I', irq))
    uc.mem_write(task + 0x710, struct.pack('<Q', 0x12345678))
    uc.reg_write(arm.UC_ARM64_REG_X0, client)
    uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
    uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
    events = []

    def hook(machine, pc, size, unused):
        word = int.from_bytes(machine.mem_read(pc, 4), 'little')
        if word & ~31 == 0xd5384100:
            machine.reg_write(arm.UC_ARM64_REG_X0 + (word & 31), task)
            machine.reg_write(arm.UC_ARM64_REG_PC, pc + 4)
        elif pc == DISABLE:
            events.append(['disable_irq', machine.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff])
        elif pc in (WRITE, READ):
            a, b, c = (machine.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
            if a != dev:
                raise AssertionError('Unexpected device')
            if pc == READ:
                events.append(['read', b & 0xffff])
                if read_status == 0:
                    machine.mem_write(c, struct.pack('<I', value))
                status = read_status
            else:
                events.append(['write', b & 0xffff, c & 0xffffffff])
                status = write_status
            machine.reg_write(arm.UC_ARM64_REG_X0, status & 0xffffffff)
        elif pc == PRINT:
            machine.reg_write(arm.UC_ARM64_REG_X0, 0)
        elif pc == STACK_FAIL:
            raise AssertionError('Stack check failed')

    uc.hook_add(UC_HOOK_CODE, hook)
    uc.emu_start(CODE, STOP, count=5000)
    if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
        raise AssertionError('Function did not return')
    return {'events': events, 'device': bytes(uc.mem_read(dev, 0x40)).hex()}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate', 'output'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    if hashlib.sha256(a.stock.read_bytes()).hexdigest() != STOCK_SHA:
        raise SystemExit('Unexpected stock module')
    codes = [extract(path, 'aw9620x_i2c_shutdown', NAMES, {'disable_irq': DISABLE, '_printk': PRINT})
             for path in (a.stock, a.candidate)]
    rng = random.Random(9627)
    count = 0
    for state, irq, rs, ws in itertools.product((0, 1, 2, 255), (0, 1, 255, 4095),
                                                (0, -5), (0, -5)):
        value = rng.getrandbits(32)
        before, after = (run(code, state, irq, rs, ws, value) for code in codes)
        expected = ([['disable_irq', irq]] if state == 0 else [])
        expected += [['read', 0x4410], ['write', 0x4408, 2]]
        if before != after or after['events'] != expected:
            raise AssertionError((state, irq, rs, ws, before, after))
        count += 1
    result = {'stock_sha256': STOCK_SHA,
              'candidate_sha256': hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              'cases': count, 'match': True,
              'scope': 'Shutdown only. IRQ, I2C, logs and stack canary are simulated; '
                       'no hardware or shutdown sequence was executed.'}
    a.output.write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
