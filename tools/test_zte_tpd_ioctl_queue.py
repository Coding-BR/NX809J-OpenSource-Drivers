#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare queued-report type registration using simulated kernel services."""
import argparse
import collections
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from unicorn import arm64_const as arm
from test_zte_tpd_ioctls import Ioctl, SYN, TCM, USER, PARAM
from test_zte_tpd_gestures import TEXT, STACK


class KernelTrap(Exception):
    """A kernel bounds check terminated the emulated operation."""


class QueueIoctl(Ioctl):
    def __init__(self, path):
        super().__init__(path)
        with path.open('rb') as stream:
            symbols = ELFFile(stream).get_section_by_name('.symtab')
            self.callback = TEXT + symbols.get_symbol_by_name('syna_cdev_process_reports')[0]['st_value']
            address = TEXT + symbols.get_symbol_by_name('syna_tcm_set_data_duplicator')[0]['st_value']
        self.uc.hook_add(UC_HOOK_CODE, self.duplicate, begin=address, end=address)
        start, _ = self.fn[self.functions[0]]
        self.uc.hook_add(UC_HOOK_CODE, self.setup, begin=start, end=start)

    def setup(self, uc, pc, size, ctx):
        uc.mem_write(USER, struct.pack('<IIQ', self.length, self.capacity, PARAM))
        uc.mem_write(PARAM, self.payload)
        uc.mem_write(SYN + 0x57c, struct.pack('<I', self.mode))

    def duplicate(self, uc, pc, size, ctx):
        x, y, z, w = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(4))
        self.calls.append(('duplicate', x == TCM, y & 255, z == self.callback, w == SYN))
        result = -5 if (y & 255) == self.fail else 0
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def service(self, uc, pc, size, ctx):
        name = self.stubs.get(pc)
        x, y, n = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(3))
        if name in ('__copy_overflow', '_copy_overflow', 'fortify_panic', '__fortify_panic'):
            self.calls.append(('trap', name))
            raise KernelTrap()
        if name in ('__arch_copy_from_user', 'raw_copy_from_user') and y == PARAM:
            self.calls.append(('payload', n))
            remainder = min(n, self.rem)
            if n - remainder:
                uc.mem_write(x, bytes(uc.mem_read(y, n - remainder)))
            uc.reg_write(arm.UC_ARM64_REG_X0, remainder)
        else:
            super().service(uc, pc, size, ctx)

    def exercise(self, case):
        self.length, self.capacity, self.mode, pattern, self.fail, self.rem = case
        self.payload = bytes(0 if pattern == 0 else 1 if pattern == 1 else
                             (1 if i in (0, 3, 127, 255) else 2) if pattern == 2 else i % 4
                             for i in range(256))
        # A poisoned stack makes initialization of the entire queue observable.
        self.uc.mem_write(STACK, b'\xa5' * 0x4000)
        try:
            return self.run(23, 0, True, 0, 1, (0, 0), (8, 16))[:2]
        except KernelTrap:
            return 'trap', self.calls.copy()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = QueueIoctl(a.stock), QueueIoctl(a.candidate)
    count, failed, failures, coverage = 0, 0, [], collections.Counter()
    cases = itertools.product((0, 1, 4, 255, 256, 257), (0, 255, 256, 4096), (0, 3),
                              (0, 1, 2, 3), (-1, 0, 3, 255), (0, 1, 256))
    for case in cases:
        x, y = stock.exercise(case), candidate.exercise(case)
        count += 1
        coverage.update(c[0] for c in x[1])
        if x != y:
            failed += 1
            if len(failures) < 5:
                failures.append(dict(case=case, stock_result=x[0], candidate_result=y[0],
                                     stock_calls=len(x[1]), candidate_calls=len(y[1])))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-failed, match=not failed,
                          observed_services=dict(coverage), failures=failures, device_access=False,
                          scope='Queued-report registration with simulated callbacks and user copies'),
                     indent=2))
    if failed or not all(coverage[k] for k in ('duplicate', 'payload', 'trap')):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
