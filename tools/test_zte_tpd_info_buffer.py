#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare managed application-info buffer replacement under lookup failures."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_zte_tpd_ioctl_app_buffer import AppBuffer, TASK, arm


class LookupBuffer(AppBuffer):
    def helper(self, uc, pc, size, name):
        if name != 'syna_request_managed_device':
            return super().helper(uc, pc, size, name)
        self.requests += 1
        self.calls.append(('device', self.requests))
        failed = bool(self.mask & (1 << (self.requests - 1)))
        uc.reg_write(arm.UC_ARM64_REG_X0, 0 if failed else TASK)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def check(self, length, capacity, pointer, old, mask, alloc_fail, remainder):
        self.mask = mask
        return self.exercise((length, capacity, pointer, old, 1, 0, -1, alloc_fail, remainder))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = (LookupBuffer(path) for path in (a.stock, a.candidate))
    count = 0
    for case in itertools.product((0, 1, 8), (0, 8), (False, True), (False, True),
                                  range(4), (False, True), (0, 1, 8)):
        x, y = stock.check(*case), candidate.check(*case)
        if x != y:
            raise AssertionError((case, x[0], y[0], x[1:] == y[1:]))
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope='Managed buffer replacement, independent device lookup failures, allocation and copies modeled.'), indent=2))


if __name__ == '__main__':
    main()
