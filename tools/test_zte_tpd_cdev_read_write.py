#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare character-device read and write wrappers with mocked raw IO."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from test_zte_tpd_cdev_open import Open, MEM, PLATFORM, STATE, TEXT, STACK, STOP, arm

USER = MEM + 0x5000
RAW = ('syna_cdev_ioctl_raw_read', 'syna_cdev_ioctl_raw_write')


class ReadWrite(Open):
    functions = ('syna_cdev_read', 'syna_cdev_write')
    services = dict.fromkeys(('_printk', 'mutex_lock', 'mutex_unlock', *RAW), 0)

    def __init__(self, path):
        super().__init__(path)
        with path.open('rb') as stream:
            syms = ELFFile(stream).get_section_by_name('.symtab')
            for name in RAW:
                address = TEXT + syms.get_symbol_by_name(name)[0]['st_value']
                self.uc.mem_write(address, struct.pack('<I', 0xd65f03c0))
                self.uc.hook_add(UC_HOOK_CODE, self.direct, begin=address, end=address, user_data=name)

    def raw_call(self, uc, name):
        x, y, z, w = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(4))
        self.calls.append((name, x, y, z & 0xffffffff, w & 0xffffffff))
        uc.reg_write(arm.UC_ARM64_REG_X0, self.raw_result)

    def direct(self, uc, pc, size, name):
        self.raw_call(uc, name)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        if name in RAW:
            self.raw_call(uc, name)
        else:
            super().service(uc, pc, size, ctx)

    def run(self, operation, count, raw_result, missing=False):
        uc = self.uc
        self.raw_result = raw_result & 0xffffffffffffffff
        self.calls = []
        uc.mem_write(MEM, bytes(0x10000))
        uc.mem_write(self.symbols['g_cdev_data'], struct.pack('<Q', 0 if missing else PLATFORM))
        uc.mem_write(PLATFORM+0xa8, struct.pack('<Q', STATE))
        for reg, value in ((arm.UC_ARM64_REG_X0, 0), (arm.UC_ARM64_REG_X1, USER),
                           (arm.UC_ARM64_REG_X2, count), (arm.UC_ARM64_REG_X3, USER+8),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK+0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn['syna_cdev_' + operation][0], STOP, count=10000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return uc.reg_read(arm.UC_ARM64_REG_X0), self.calls.copy()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--'+name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = ReadWrite(a.stock), ReadWrite(a.candidate)
    failures, count = [], 0
    for case in itertools.product(('read', 'write'),
                                  (0, 1, 2, 4096, 0xffffffff, 0x100000000,
                                   0x100000001, 0xffffffffffffffff),
                                  (-5, 0, 1, 4096, 0xffffffff, 0x100000001)):
        count += 1
        if stock.run(*case) != candidate.run(*case):
            failures.append(list(case))
    guards = [candidate.run(op, 1, 0, True) == (0xffffffffffffffed, [])
              for op in ('read', 'write')]
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          match=not failures, passed=count-len(failures), case_count=count,
                          failures=failures[:10], invalid_input_guards_passed=sum(guards),
                          invalid_input_guard_cases=len(guards), device_access=False,
                          scope='Read and write wrappers, count truncation and raw results'), indent=2))
    if failures or not all(guards):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
