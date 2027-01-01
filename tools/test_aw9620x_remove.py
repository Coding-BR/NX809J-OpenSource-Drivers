#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare AW9620x removal calls on ARM64 with kernel services simulated."""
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

CALLS = ('input_unregister_device', 'input_free_device', 'sysfs_remove_group',
         'regulator_disable', 'regulator_put')
STUBS = {name: SERVICES + i * 16 for i, name in enumerate(CALLS)}


def run(code, mask, power, disable_status):
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for loc, size in ((CODE, 0x1000), (SERVICES, 0x1000), (DATA, 0x6000),
                      (STACK, 0x4000), (STOP, 0x1000)):
        uc.mem_map(loc, size)
    uc.mem_write(CODE, code)
    for loc in (*STUBS.values(), PRINT, STACK_FAIL):
        uc.mem_write(loc, struct.pack('<I', 0xd65f03c0))
    client, dev, channels, regulator = (DATA + i * 0x1000 for i in (1, 2, 3, 4))
    uc.mem_write(client + 0xb8, struct.pack('<Q', dev))
    uc.mem_write(dev + 1, bytes([power]))
    uc.mem_write(dev + 0x1f8, struct.pack('<Q', regulator))
    uc.mem_write(dev + 0x200, struct.pack('<Q', channels))
    for i in range(8):
        pointer = DATA + 0x5000 + i * 0x10 if mask & (1 << i) else 0
        uc.mem_write(channels + i * 0x30 + 8, struct.pack('<Q', pointer))
    uc.reg_write(arm.UC_ARM64_REG_X0, client)
    uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
    uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
    events = []
    reverse = {v: k for k, v in STUBS.items()}

    def hook(machine, pc, size, unused):
        if pc in reverse:
            name = reverse[pc]
            arg = machine.reg_read(arm.UC_ARM64_REG_X0)
            if name == 'sysfs_remove_group':
                if arg != client + 0x20:
                    raise AssertionError('Unexpected kobject')
                # Group address is a link-time relocation. Only order is compared.
                events.append([name])
            else:
                events.append([name, arg])
            if name == 'regulator_disable':
                machine.reg_write(arm.UC_ARM64_REG_X0, disable_status & 0xffffffff)
        elif pc == STACK_FAIL:
            raise AssertionError('Stack check failed')
    uc.hook_add(UC_HOOK_CODE, hook)
    uc.emu_start(CODE, STOP, count=5000)
    if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
        raise AssertionError('Function did not return')
    pointers = [int.from_bytes(uc.mem_read(channels + i * 0x30 + 8, 8), 'little')
                for i in range(8)]
    return {'events': events, 'pointers': pointers}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate', 'output'):
        p.add_argument('--' + name, type=Path, required=True)
    p.add_argument('--lifecycle-fixed', action='store_true',
                   help='Check the intentional Linux input ownership correction')
    a = p.parse_args()
    if hashlib.sha256(a.stock.read_bytes()).hexdigest() != STOCK_SHA:
        raise SystemExit('Unexpected stock module')
    codes = [extract(path, 'aw9620x_i2c_remove', (), STUBS)
             for path in (a.stock, a.candidate)]
    count = 0
    for mask, power, status in itertools.product(range(256), (0, 1), (0, -5)):
        before, after = (run(code, mask, power, status) for code in codes)
        expected = []
        for i in range(8):
            pointer = DATA + 0x5000 + i * 0x10 if mask & (1 << i) else 0
            expected.append(['input_unregister_device', pointer])
            if pointer:
                expected.append(['input_free_device', pointer])
        expected.append(['sysfs_remove_group'])
        if power:
            expected += [['regulator_disable', DATA + 0x4000],
                         ['regulator_put', DATA + 0x4000]]
        if before['events'] != expected:
            raise AssertionError(('stock', mask, power, status, before, expected))
        if a.lifecycle_fixed:
            wanted = [event for event in expected if event[0] != 'input_free_device'
                      and event != ['input_unregister_device', 0]]
            if after['events'] != wanted or any(after['pointers']):
                raise AssertionError(('candidate', mask, power, status, after, wanted))
        elif before != after:
            raise AssertionError((mask, power, status, before, after))
        count += 1
    result = {'stock_sha256': STOCK_SHA,
              'candidate_sha256': hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              'cases': count, 'match': not a.lifecycle_fixed,
              'intentional_lifecycle_fix': a.lifecycle_fixed,
              'scope': 'Removal call order and arguments only. Services and reference counts '
                       'are simulated; sysfs group identity and real resource lifetime are not tested.'}
    a.output.write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
