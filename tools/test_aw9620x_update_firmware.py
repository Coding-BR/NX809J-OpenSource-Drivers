#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare AW9620x firmware wrapper arguments and return with mocked update."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm
from test_aw9620x_reg_read_all_val import CODE, SERVICES, DATA, STACK, STOP, PRINT, STACK_FAIL, STOCK_SHA, extract


def run(code, flag, offset, length, version, status):
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for loc, size in ((CODE, 0x1000), (SERVICES, 0x1000), (DATA, 0x10000),
                      (STACK, 0x4000), (STOP, 0x1000)):
        uc.mem_map(loc, size)
    uc.mem_write(CODE, code)
    for loc in (SERVICES, PRINT, STACK_FAIL):
        uc.mem_write(loc, struct.pack('<I', 0xd65f03c0))
    device, binary, task = DATA + 0x1000, DATA + 0x3000, DATA + 0x8000
    uc.mem_write(device + 7, bytes([flag]))
    uc.mem_write(device + 0x284, struct.pack('<I', 0xdeadbeef))
    for pos, value in ((0x50, length), (0x54, offset), (0x64, version)):
        uc.mem_write(binary + pos, struct.pack('<I', value))
    uc.mem_write(task + 0x710, struct.pack('<Q', 0x12345678))
    uc.reg_write(arm.UC_ARM64_REG_X0, device)
    uc.reg_write(arm.UC_ARM64_REG_X1, binary)
    uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
    uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
    calls = []

    def hook(machine, pc, size, unused):
        word = int.from_bytes(machine.mem_read(pc, 4), 'little')
        if word & ~31 == 0xd5384100:
            machine.reg_write(arm.UC_ARM64_REG_X0 + (word & 31), task)
            machine.reg_write(arm.UC_ARM64_REG_PC, pc + 4)
        elif pc == SERVICES:
            args = [machine.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(5)]
            calls.append([args[0] == device, args[1] & 255,
                          args[2] - (binary + 0x20e8), args[3] & 0xffffffff,
                          args[4] & 0xffffffff])
            machine.reg_write(arm.UC_ARM64_REG_X0, status & 0xffffffff)
        elif pc == PRINT:
            machine.reg_write(arm.UC_ARM64_REG_X0, 0)
        elif pc == STACK_FAIL:
            raise AssertionError('Stack check failed')

    uc.hook_add(UC_HOOK_CODE, hook)
    uc.emu_start(CODE, STOP, count=2000)
    if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
        raise AssertionError('Function did not return')
    return {'return': uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff,
            'version': int.from_bytes(uc.mem_read(device + 0x284, 4), 'little'),
            'calls': calls}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate', 'output'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    if hashlib.sha256(a.stock.read_bytes()).hexdigest() != STOCK_SHA:
        raise SystemExit('Unexpected stock module')
    codes = [extract(path, 'aw9620x_update_firmware', (),
                     {'aw9620x_fw_update': SERVICES})
             for path in (a.stock, a.candidate)]
    count = 0
    for flag, offset, length, version, status in itertools.product(
            (0, 1, 255), (0, 1, 0x100, 0x1000), (0, 1, 0x8000, 0xffffffff),
            (0, 1, 0x80000000, 0xffffffff), (0, -1, -4, -5, 1)):
        results = [run(code, flag, offset, length, version, status) for code in codes]
        expected = {'return': status & 0xffffffff, 'version': version,
                    'calls': [[True, flag, offset, length, version]]}
        if results != [expected, expected]:
            raise AssertionError(f'Wrapper mismatch: {results=} {expected=}')
        count += 1
    report = {'stock_sha256': STOCK_SHA,
              'candidate_sha256': hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              'cases': count, 'match': True,
              'scope': 'Only wrapper arguments, version storage and return. Firmware update, '
                       'logging and hardware are simulated or omitted.'}
    a.output.write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
