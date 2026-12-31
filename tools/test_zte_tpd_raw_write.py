#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare raw-write ioctl paths with simulated user copies and transport."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from unicorn import arm64_const as arm
from test_zte_tpd_raw_read import RawRead, READ


class RawWrite(RawRead):
    functions = ('syna_cdev_ioctl_raw_write',)
    callback_offset = 0x28
    services = RawRead.services | dict.fromkeys(
        ('__arch_copy_from_user', '_copy_from_user', '__copy_from_user'), 0)

    def read(self, uc, pc, size, context):
        x, y, n = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
        self.calls.append(('write', x, y, n & 0xffffffff, bytes(uc.mem_read(y, n)).hex()))
        uc.reg_write(arm.UC_ARM64_REG_X0, self.read_result & 0xffffffff)

    def service(self, uc, pc, size, context):
        name = self.stubs.get(pc)
        if name not in ('__arch_copy_from_user', '_copy_from_user', '__copy_from_user'):
            return super().service(uc, pc, size, context)
        x, y, n = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
        remaining = (n + 1) // 2 if self.copy_fail else 0
        if n > remaining:
            uc.mem_write(x, bytes(uc.mem_read(y, n - remaining)))
        if remaining and name == '_copy_from_user':
            uc.mem_write(x + n - remaining, bytes(remaining))
        self.calls.append(('copy_from', x, y, n, remaining))
        uc.reg_write(arm.UC_ARM64_REG_X0, remaining)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        ap.add_argument('--' + name, type=Path, required=True)
    args = ap.parse_args()
    old, new = RawWrite(args.stock, True), RawWrite(args.candidate, False)
    failures, count = [], 0
    for case in itertools.product((0, 4, 16), (0, 1, 4, 8), (0, 4, 16),
                                  (False, True), (False, True), (0, 3, -5),
                                  ((False, False), (False, True), (True, False), (True, True)),
                                  (False, True), (False, True), (0, 1)):
        a, b = old.run(*case), new.run(*case)
        count += 1
        if a != b:
            failures.append(dict(case=case, stock=a, candidate=b))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          match=not failures, passed=count-len(failures), case_count=count,
                          failures=failures[:5], device_access=False,
                          scope='Raw write, partial user copies, callback and lock cleanup with mocked services'), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
