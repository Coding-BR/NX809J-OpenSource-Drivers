#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the initial firmware version decision without executing an update."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm
from test_aw9620x_reg_read_all_val import CODE, SERVICES, DATA, STACK, STOP, PRINT, STACK_FAIL, STOCK_SHA, extract


def run(code, flag, installed, incoming, read_status):
    # Both reviewed binaries branch to the update protocol at this offset.
    branch = int.from_bytes(code[0x10c:0x110], 'little')
    if branch & 0xff00001f != 0x54000001:
        raise ValueError('Expected B.NE at the version gate')
    delta = (branch >> 5) & 0x7ffff
    if delta & 0x40000:
        delta -= 0x80000
    gate = 0x10c + delta * 4
    if gate != 0x13c or code[gate:gate + 4] != struct.pack('<I', 0xf9401a61):
        raise ValueError('Unexpected update protocol entry')
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for loc, size in ((CODE, 0x2000), (SERVICES, 0x1000), (DATA, 0x4000),
                      (STACK, 0x4000), (STOP, 0x1000)):
        uc.mem_map(loc, size)
    uc.mem_write(CODE, code)
    for loc in (SERVICES, PRINT, STACK_FAIL, SERVICES + 0x200, SERVICES + 0x210):
        uc.mem_write(loc, struct.pack('<I', 0xd65f03c0))
    device, task = DATA + 0x1000, DATA + 0x2000
    uc.mem_write(task + 0x710, struct.pack('<Q', 0x12345678))
    for reg, val in ((arm.UC_ARM64_REG_X0, device), (arm.UC_ARM64_REG_X1, flag),
                     (arm.UC_ARM64_REG_X2, DATA + 0x3000),
                     (arm.UC_ARM64_REG_X3, 32), (arm.UC_ARM64_REG_X4, incoming),
                     (arm.UC_ARM64_REG_SP, STACK + 0x3ff0),
                     (arm.UC_ARM64_REG_X30, STOP)):
        uc.reg_write(reg, val)
    reads = []
    reached = False

    def hook(machine, pc, size, unused):
        nonlocal reached
        word = int.from_bytes(machine.mem_read(pc, 4), 'little')
        if pc == CODE + gate:
            reached = True
            machine.emu_stop()
        elif word & ~31 == 0xd5384100:
            machine.reg_write(arm.UC_ARM64_REG_X0 + (word & 31), task)
            machine.reg_write(arm.UC_ARM64_REG_PC, pc + 4)
        elif pc == SERVICES:
            obj, reg, out = (machine.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
            if obj != device:
                raise AssertionError('Unexpected device')
            reads.append(reg & 0xffff)
            if read_status == 0:
                machine.mem_write(out, struct.pack('<I', installed))
            machine.reg_write(arm.UC_ARM64_REG_X0, read_status & 0xffffffff)
        elif pc == PRINT:
            machine.reg_write(arm.UC_ARM64_REG_X0, 0)
        elif pc in (STACK_FAIL, SERVICES + 0x200, SERVICES + 0x210):
            raise AssertionError('Unexpected service before firmware gate')

    uc.hook_add(UC_HOOK_CODE, hook)
    uc.emu_start(CODE, STOP, count=2000)
    pc = uc.reg_read(arm.UC_ARM64_REG_PC)
    if not reached and pc != STOP:
        raise AssertionError('Function did not return')
    return {'update_path': reached, 'reads': reads,
            'return': None if reached else uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate', 'output'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    if hashlib.sha256(a.stock.read_bytes()).hexdigest() != STOCK_SHA:
        raise SystemExit('Unexpected stock module')
    codes = [extract(path, 'aw9620x_fw_update', ('aw9620x_i2c_read',),
                     {'msleep': SERVICES + 0x200, 'usleep_range_state': SERVICES + 0x210})
             for path in (a.stock, a.candidate)]
    count = 0
    values = (0, 1, 0x7fffffff, 0x80000000, 0xffffffff)
    for args in itertools.product((0, 1, 255), values, values, (0, -5)):
        old, new = (run(code, *args) for code in codes)
        flag, installed, incoming, status = args
        update = bool(flag or status < 0 or installed != incoming)
        expected = {'update_path': update, 'reads': [] if flag else [0x1a10],
                    'return': None if update else 0}
        if old != expected or new != expected:
            raise AssertionError(f'Version decision differs: {args=} {old=} {new=} {expected=}')
        count += 1
    report = {'stock_sha256': STOCK_SHA,
              'candidate_sha256': hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              'cases': count, 'match': True,
              'scope': 'Initial version decision and read failure only. Stops at protocol entry; '
                       'no firmware transfer, physical hardware or logs are tested.'}
    a.output.write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
