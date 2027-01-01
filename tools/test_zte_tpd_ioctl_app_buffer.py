#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the application-info ioctl with simulated allocation and user copies."""
import argparse
import collections
import hashlib
import itertools
import json
from pathlib import Path
import struct

from unicorn import UC_HOOK_CODE
from unicorn import arm64_const as arm
from test_zte_tpd_ioctls import Ioctl, TASK, SYN, USER, PARAM, CONFIG

OLD = TASK + 0xb000


class AppBuffer(Ioctl):
    def __init__(self, path):
        super().__init__(path)
        start, _ = self.fn[self.functions[0]]
        self.uc.hook_add(UC_HOOK_CODE, self.setup, begin=start, end=start)

    def setup(self, uc, pc, size, ctx):
        uc.mem_write(USER, struct.pack('<IIQ', self.length, self.capacity, PARAM if self.pointer else 0))
        uc.mem_write(PARAM, bytes(range(64)))
        uc.mem_write(CONFIG, b'\xa5' * 64)
        uc.mem_write(OLD, b'\x5a' * 64)
        uc.mem_write(SYN + 0x5a8, struct.pack('<Q', OLD if self.old else 0))
        uc.mem_write(SYN + 0x582, bytes((self.enabled,)))
        uc.mem_write(SYN + 0x57c, struct.pack('<I', self.mode))
        self.requests = 0

    def helper(self, uc, pc, size, name):
        if name == 'syna_request_managed_device':
            self.requests += 1
            self.calls.append(('device', self.requests))
            uc.reg_write(arm.UC_ARM64_REG_X0, 0 if self.requests == self.fail_device else TASK)
            uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))
        else:
            super().helper(uc, pc, size, name)

    def service(self, uc, pc, size, ctx):
        name = self.stubs.get(pc)
        x, y, n = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
        if name == 'devm_kmalloc':
            self.calls.append(('alloc', n))
            result = 0 if self.fail_alloc else CONFIG
        elif name == 'devm_kfree':
            self.calls.append(('free', 'old' if y == OLD else 'new' if y == CONFIG else hex(y)))
            result = 0
        elif name in ('__arch_copy_from_user', 'raw_copy_from_user') and y in (PARAM, 0):
            self.calls.append(('copy_payload', n))
            if n > 64:
                raise ValueError(n)
            result = n if not y else min(n, self.rem)
            if n - result:
                uc.mem_write(x, bytes(uc.mem_read(y, n - result)))
        else:
            super().service(uc, pc, size, ctx)
            return
        uc.reg_write(arm.UC_ARM64_REG_X0, result)

    def exercise(self, case):
        (self.length, self.capacity, self.pointer, self.old, self.enabled, self.mode,
         self.fail_device, self.fail_alloc, self.rem) = case
        out = self.run(26, 0, True, 0, 1, (0, 0), (8, 16))
        return out[:2], *(bytes(self.uc.mem_read(a, n)).hex()
                           for a, n in ((USER, 16), (CONFIG, 64), (OLD, 64), (SYN + 0x5a8, 8)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = AppBuffer(a.stock), AppBuffer(a.candidate)
    count, failed, failures, services = 0, 0, [], collections.Counter()
    cases = itertools.product((0, 1, 8, 32), (0, 1, 8, 32), (False, True),
                              (False, True), (0, 1), (0, 3), (0, 1, 2, 3),
                              (False, True), (0, 1, 8, 32))
    for case in cases:
        x, y = stock.exercise(case), candidate.exercise(case)
        count += 1
        services.update(call[0] for call in x[0][1])
        if x != y:
            failed += 1
            if len(failures) < 5:
                failures.append(dict(case=case, stock=x[0], candidate=y[0],
                                     memory_matches=x[1:] == y[1:]))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-failed, match=failed == 0,
                          observed_services=dict(services), failures=failures,
                          device_access=False,
                          scope='Application-info ioctl with simulated device lookup, allocation and user copies'),
                     indent=2))
    if failed or not all(services[k] for k in ('device', 'alloc', 'free', 'copy_payload')):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
