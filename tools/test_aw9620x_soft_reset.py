#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare AW9620x soft-reset I2C and delay sequences on simulated ARM64."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm
from test_aw9620x_reg_read_all_val import (
    CODE, SERVICES, DATA, STACK, STOP, PRINT, STACK_FAIL, STOCK_SHA, extract,
)

WRITE, USLEEP, MSLEEP = SERVICES, SERVICES + 0x100, SERVICES + 0x110


def run(code, address, statuses):
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for loc, size in ((CODE, 0x1000), (SERVICES, 0x1000), (DATA, 0x4000),
                      (STACK, 0x4000), (STOP, 0x1000)):
        uc.mem_map(loc, size)
    uc.mem_write(CODE, code)
    for loc in (WRITE, USLEEP, MSLEEP, PRINT, STACK_FAIL):
        uc.mem_write(loc, struct.pack('<I', 0xd65f03c0))
    dev, client, task = DATA + 0x1000, DATA + 0x2000, DATA + 0x3000
    uc.mem_write(dev + 0x28, struct.pack('<Q', client))
    uc.mem_write(client + 2, struct.pack('<H', address))
    uc.mem_write(task + 0x710, struct.pack('<Q', 0x12345678))
    uc.reg_write(arm.UC_ARM64_REG_X0, dev)
    uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
    uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
    events, writes = [], 0

    def hook(machine, pc, size, unused):
        nonlocal writes
        word = int.from_bytes(machine.mem_read(pc, 4), 'little')
        if word & ~31 == 0xd5384100:
            machine.reg_write(arm.UC_ARM64_REG_X0 + (word & 31), task)
            machine.reg_write(arm.UC_ARM64_REG_PC, pc + 4)
        elif pc == WRITE:
            obj, reg, value = (machine.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
            if obj != dev:
                raise AssertionError('Unexpected device')
            addr = int.from_bytes(machine.mem_read(client + 2, 2), 'little')
            events.append(['write', reg & 0xffff, value & 0xffffffff, addr])
            status = statuses[writes] if writes < len(statuses) else 0
            writes += 1
            machine.reg_write(arm.UC_ARM64_REG_X0, status & 0xffffffff)
        elif pc == USLEEP:
            events.append(['usleep', *(machine.reg_read(arm.UC_ARM64_REG_X0 + i)
                                        for i in range(3))])
        elif pc == MSLEEP:
            events.append(['msleep', machine.reg_read(arm.UC_ARM64_REG_X0)])
        elif pc == PRINT:
            machine.reg_write(arm.UC_ARM64_REG_X0, 0)
        elif pc == STACK_FAIL:
            raise AssertionError('Stack check failed')
    uc.hook_add(UC_HOOK_CODE, hook)
    uc.emu_start(CODE, STOP, count=5000)
    if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
        raise AssertionError('Function did not return')
    return {'return': uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff,
            'address': int.from_bytes(uc.mem_read(client + 2, 2), 'little'),
            'events': events}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate', 'output'):
        p.add_argument('--' + name, type=Path, required=True)
    p.add_argument('--allow-differences', action='store_true',
                   help='Record a diagnostic baseline even if sequences differ')
    a = p.parse_args()
    if hashlib.sha256(a.stock.read_bytes()).hexdigest() != STOCK_SHA:
        raise SystemExit('Unexpected stock module')
    codes = [extract(path, 'aw9620x_soft_reset', ('aw9620x_i2c_write',),
                     {'usleep_range_state': USLEEP, 'msleep': MSLEEP})
             for path in (a.stock, a.candidate)]
    count = differences = 0
    examples = []
    # The local I2C write helper returns 0 or -AW_ERR. The compiler uses
    # that contract when optimizing the candidate.
    for addr, statuses in itertools.product((0x12, 0x13, 0x28),
                                            itertools.product((-1, 0), repeat=6)):
        old, new = (run(code, addr, statuses) for code in codes)
        count += 1
        if old != new:
            differences += 1
            if len(examples) < 3:
                examples.append({'address': addr, 'statuses': statuses, 'stock': old,
                                 'candidate': new})
    a.output.write_text(json.dumps({'stock_sha256': STOCK_SHA,
        'candidate_sha256': hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
        'cases': count, 'differences': differences, 'match': differences == 0,
        'examples': examples, 'scope': 'I2C writes, delays and address changes simulated. '
        'Logs and physical reset are not tested.'}, indent=2) + '\n')
    return 0 if not differences or a.allow_differences else 1


if __name__ == '__main__':
    raise SystemExit(main())
