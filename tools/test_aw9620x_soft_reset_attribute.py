#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the soft_rst sysfs callback with parsing and reset services mocked."""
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

RESET, PARSE = SERVICES, SERVICES + 32


def run(code, parse_status, flag, count, reset_status):
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for loc, size in ((CODE, 0x1000), (SERVICES, 0x1000), (DATA, 0x4000),
                      (STACK, 0x4000), (STOP, 0x1000)):
        uc.mem_map(loc, size)
    uc.mem_write(CODE, code)
    for loc in (RESET, PARSE, PRINT, STACK_FAIL):
        uc.mem_write(loc, struct.pack('<I', 0xd65f03c0))
    task, device, aw, buf = (DATA + x for x in (0x1000, 0x1800, 0x2000, 0x3000))
    uc.mem_write(task + 0x710, struct.pack('<Q', 0x12345678))
    uc.mem_write(device + 0x98, struct.pack('<Q', aw + 0x38))
    for i, value in enumerate((device, 0, buf, count)):
        uc.reg_write(arm.UC_ARM64_REG_X0 + i, value)
    uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
    uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
    events = []

    def hook(machine, pc, size, unused):
        word = int.from_bytes(machine.mem_read(pc, 4), 'little')
        if word & ~31 == 0xd5384100:
            machine.reg_write(arm.UC_ARM64_REG_X0 + (word & 31), task)
            machine.reg_write(arm.UC_ARM64_REG_PC, pc + 4)
        elif pc == PARSE:
            ptr, base, dest = (machine.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
            events.append(['parse', ptr == buf, base])
            if not parse_status:
                machine.mem_write(dest, struct.pack('<I', flag))
            machine.reg_write(arm.UC_ARM64_REG_X0, parse_status & 0xffffffff)
        elif pc == RESET:
            events.append(['reset', machine.reg_read(arm.UC_ARM64_REG_X0) == aw])
            machine.reg_write(arm.UC_ARM64_REG_X0, reset_status & 0xffffffff)
        elif pc == PRINT:
            machine.reg_write(arm.UC_ARM64_REG_X0, 0)
        elif pc == STACK_FAIL:
            raise AssertionError('Stack check failed')

    uc.hook_add(UC_HOOK_CODE, hook)
    uc.emu_start(CODE, STOP, count=1000)
    if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
        raise AssertionError('Callback did not return')
    return uc.reg_read(arm.UC_ARM64_REG_X0), events


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate', 'output'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    if hashlib.sha256(a.stock.read_bytes()).hexdigest() != STOCK_SHA:
        raise SystemExit('Unexpected stock module')
    codes = [extract(path, 'aw9620x_soft_rst_set', ('aw9620x_soft_reset',),
                     {'kstrtouint': PARSE}) for path in (a.stock, a.candidate)]
    cases = 0
    for status, flag, count, reset_status in itertools.product(
            (0, -22, -34), (0, 1, 2, 0xffffffff), (0, 1, 4096), (0, -1)):
        before, after = (run(code, status, flag, count, reset_status) for code in codes)
        expected = [['parse', True, 0]]
        if not status and flag == 1:
            expected.append(['reset', True])
        if before != after or after != (count, expected):
            raise AssertionError((status, flag, count, reset_status, before, after))
        cases += 1
    result = {'stock_sha256': STOCK_SHA,
              'candidate_sha256': hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              'cases': cases, 'match': True,
              'scope': 'Sysfs return and dispatch only. Integer parsing, reset and logs '
                       'are mocked; no sysfs or hardware operation is performed.'}
    a.output.write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
