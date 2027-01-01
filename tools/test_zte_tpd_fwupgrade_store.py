#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare firmware staging with mocked user input and allocations."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from unicorn import UC_HOOK_CODE
from test_zte_tpd_gestures import Touch, DEVICE, STACK, STOP, STUB, arm

EXTERNAL = 0xd00000
MEM = 0xe00000
OLD, NEW, OLD_DATA, NEW_DATA, CALLBACK = (MEM + i * 0x2000 for i in range(5))


def put(uc, address, fmt, *values):
    uc.mem_write(address, struct.pack(fmt, *values))


class FirmwareStore(Touch):
    functions = ('tpfwupgrade_store',)
    services = dict.fromkeys(('kstrtouint_from_user', '_printk', 'mutex_lock',
                              'mutex_unlock', '__kmalloc_cache_noprof', 'vmalloc_noprof',
                              'vfree', 'kfree', 'memset', '__stack_chk_fail',
                              '__fortify_panic'), 0)
    external_data = {'kmalloc_caches': EXTERNAL, 'alloc_tags': EXTERNAL+0x2000}
    extra_data = ('tpd_cdev',)
    extra_sections = (('.codetag.alloc_tags', 0xc00000),)

    def __init__(self, path):
        super().__init__(path)
        uc = self.uc
        uc.mem_map(EXTERNAL, 0x4000)
        uc.mem_map(MEM, 0x10000)
        put(uc, EXTERNAL+0x28, '<Q', EXTERNAL+0x1000)
        put(uc, CALLBACK-4, '<I', 0x4d7650a4)
        put(uc, CALLBACK, '<I', 0xd65f03c0)
        uc.hook_add(UC_HOOK_CODE, self.callback, begin=CALLBACK, end=CALLBACK)

    def callback(self, uc, pc, size, ctx):
        x = [uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(3)]
        self.calls.append(('callback', x[0], x[1], x[2] & 0xffffffff))
        uc.reg_write(arm.UC_ARM64_REG_X0, 0)

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x = [uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(4)]
        result = 0
        if name == 'kstrtouint_from_user':
            if x[2] != 10:
                raise ValueError('Unexpected radix')
            put(uc, x[3], '<I', self.value)
            result = -22 if self.parse_error else 0
        elif name == '__kmalloc_cache_noprof':
            self.calls.append(('alloc_struct', x[2] & 0xffffffff))
            if not self.fail_struct:
                result = NEW
                uc.mem_write(NEW, bytes([0xa5])*24)
        elif name == 'vmalloc_noprof':
            self.calls.append(('alloc_data', x[0]))
            if not self.fail_data:
                result = NEW_DATA
                uc.mem_write(NEW_DATA, bytes([0xa5])*8192)
        elif name in ('vfree', 'kfree', 'mutex_lock', 'mutex_unlock'):
            self.calls.append((name, x[0]))
        elif name == 'memset':
            if x[2] > 8192:
                raise ValueError('Unexpected size')
            uc.mem_write(x[0], bytes([x[1] & 255])*x[2])
            result = x[0]
        elif name in ('__stack_chk_fail', '__fortify_panic'):
            raise ValueError(name)
        elif name != '_printk':
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run(self, value, existing, data, callback, parse_error, fail_struct, fail_data):
        uc = self.uc
        self.value, self.parse_error = value, parse_error
        self.fail_struct, self.fail_data, self.calls = fail_struct, fail_data, []
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(OLD, bytes(24))
        uc.mem_write(NEW, bytes(24))
        put(uc, DEVICE+0x448, '<I', 7)
        put(uc, DEVICE+0xc58, '<Q', OLD if existing else 0)
        put(uc, DEVICE+0xe18, '<Q', CALLBACK if callback else 0)
        put(uc, OLD, '<QQ', 64, OLD_DATA if data else 0)
        for reg, val in ((arm.UC_ARM64_REG_SP_EL0, STACK+0x1000),
                         (arm.UC_ARM64_REG_X0, 0), (arm.UC_ARM64_REG_X1, MEM+0xc000),
                         (arm.UC_ARM64_REG_X2, 8), (arm.UC_ARM64_REG_X3, 0),
                         (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK+0x3ff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.fn['tpfwupgrade_store'][0], STOP, count=20000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Firmware staging did not return')
        return (uc.reg_read(arm.UC_ARM64_REG_X0), self.calls.copy(),
                bytes(uc.mem_read(DEVICE+0x448, 4)), bytes(uc.mem_read(DEVICE+0xc58, 8)),
                bytes(uc.mem_read(OLD, 24)), bytes(uc.mem_read(NEW, 24)),
                bytes(uc.mem_read(NEW_DATA, 8192)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--stock', type=Path, required=True)
    p.add_argument('--candidate', type=Path, required=True)
    a = p.parse_args()
    old, new = FirmwareStore(a.stock), FirmwareStore(a.candidate)
    failures, count, cleared = [], 0, 0
    for case in itertools.product((0, 10, 11, 64, 4096), *( (False, True), ) * 6):
        value, existing, data, callback, parse_error, fail_struct, fail_data = case
        x, y = old.run(*case), new.run(*case)
        count += 1
        if not parse_error and value >= 11 and not fail_struct and fail_data:
            # Stock retains the freed allocation pointer on vmalloc failure.
            if x[3] == struct.pack('<Q', NEW) and y[3] == bytes(8) and x[:3] == y[:3] and x[4:] == y[4:]:
                cleared += 1
                continue
        if x != y:
            failures.append(list(case))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-len(failures), match=not failures,
                          freed_pointer_cleared_cases=cleared, failures=failures[:10],
                          device_access=False, scope='Firmware staging with mocked allocations and callback'), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
