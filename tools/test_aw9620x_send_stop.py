#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the firmware stop sequence with simulated I2C and delays."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm
from test_aw9620x_reg_read_all_val import CODE, SERVICES, DATA, STACK, STOP, PRINT, STACK_FAIL, STOCK_SHA, extract

MSLEEP, USLEEP = SERVICES + 0x200, SERVICES + 0x210


def run(code, ready_after, fail_at, update_register):
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for loc, size in ((CODE, 0x1000), (SERVICES, 0x1000), (DATA, 0x4000),
                      (STACK, 0x4000), (STOP, 0x1000)):
        uc.mem_map(loc, size)
    uc.mem_write(CODE, code)
    for loc in (SERVICES, SERVICES + 16, SERVICES + 32, PRINT, STACK_FAIL, MSLEEP, USLEEP):
        uc.mem_write(loc, struct.pack('<I', 0xd65f03c0))
    dev, task = DATA + 0x1000, DATA + 0x2000
    uc.mem_write(task + 0x710, struct.pack('<Q', 0x12345678))
    uc.reg_write(arm.UC_ARM64_REG_X0, dev)
    uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
    uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
    events = []
    operations = irq_reads = 0

    def io(kind, reg, value=None):
        nonlocal operations, irq_reads
        operations += 1
        events.append([kind, reg] if kind == 'read' else [kind, reg, value])
        if operations == fail_at:
            return -1, 0
        if kind == 'read' and reg == 0x4410:
            irq_reads += 1
            return 0, 1 if ready_after is not None and irq_reads > ready_after else 2
        return 0, update_register

    def hook(machine, pc, size, unused):
        word = int.from_bytes(machine.mem_read(pc, 4), 'little')
        if word & ~31 == 0xd5384100:
            machine.reg_write(arm.UC_ARM64_REG_X0 + (word & 31), task)
            machine.reg_write(arm.UC_ARM64_REG_PC, pc + 4)
        elif pc in (SERVICES, SERVICES + 16, SERVICES + 32):
            obj, reg, arg = (machine.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
            if obj != dev:
                raise AssertionError('Unexpected device')
            reg &= 0xffff
            if pc == SERVICES:
                result, _ = io('write', reg, arg & 0xffffffff)
            elif pc == SERVICES + 16:
                result, value = io('read', reg)
                if result == 0:
                    machine.mem_write(arg, struct.pack('<I', value))
            else:
                # Model the separately checked read/modify/write helper.
                mask = arg & 0xffffffff
                data = machine.reg_read(arm.UC_ARM64_REG_X3) & 0xffffffff
                result, value = io('read', reg)
                if result == 0:
                    result, _ = io('write', reg, (value & mask) | data)
            machine.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffff)
        elif pc == MSLEEP:
            events.append(['msleep', machine.reg_read(arm.UC_ARM64_REG_X0)])
        elif pc == USLEEP:
            events.append(['usleep', *(machine.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))])
        elif pc == PRINT:
            machine.reg_write(arm.UC_ARM64_REG_X0, 0)
        elif pc == STACK_FAIL:
            raise AssertionError('Stack check failed')

    uc.hook_add(UC_HOOK_CODE, hook)
    uc.emu_start(CODE, STOP, count=100000)
    if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
        raise AssertionError('Function did not return')
    return {'return': uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, 'events': events}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate', 'output'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    if hashlib.sha256(a.stock.read_bytes()).hexdigest() != STOCK_SHA:
        raise SystemExit('Unexpected stock module')
    codes = [extract(path, 'aw9620x_send_stop_cmd', ('aw9620x_i2c_write', 'aw9620x_i2c_read'),
                     {'msleep': MSLEEP, 'usleep_range_state': USLEEP},
                     optional_names=('aw9620x_i2c_write_bits',))
             for path in (a.stock, a.candidate)]
    count = guarded = 0
    for args in itertools.product((0, 1, 9, 10, 11, None),
                                  (None, *range(1, 12)), (0, 0x12345678, 0xffffffff)):
        old, new = (run(code, *args) for code in codes)
        if args[1] == 3:
            # Stock writes zero after the failed masked read. The candidate
            # skips that write and continues the stop sequence.
            events = list(old['events'])
            if events[2:4] != [['read', 0x4744], ['write', 0x4744, 0]]:
                raise AssertionError(f'Unexpected stock failure: {old=}')
            del events[3]
            if new != {'return': old['return'], 'events': events}:
                raise AssertionError(f'Unexpected guarded difference: {args=} {old=} {new=}')
            guarded += 1
        elif old != new:
            raise AssertionError(f'Stop mismatch: {args=} {old=} {new=}')
        count += 1
    report = {'stock_sha256': STOCK_SHA,
              'candidate_sha256': hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              'cases': count, 'matching_cases': count - guarded,
              'intentional_read_failure_differences': guarded, 'match': False,
              'scope': 'I2C, read/modify/write helper, delays and logs simulated. '
                       'No physical firmware or device operation is performed.'}
    a.output.write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
