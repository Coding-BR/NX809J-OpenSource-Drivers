#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare queue registration and frame waits at additional boundaries."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_ioctl_queue import QueueIoctl, SYN, TCM, arm
from test_zte_tpd_ioctl_wait import WaitIoctl


class Queue(QueueIoctl):
    def duplicate(self, uc, pc, size, ctx):
        x, y, z, w = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(4))
        self.calls.append(('duplicate', x == TCM, y & 255, z == self.callback, w == SYN))
        result = -5 if (y & 255) == self.fail else self.success
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))


class Wait(WaitIoctl):
    def setup(self, uc, pc, size, ctx):
        super().setup(uc, pc, size, ctx)
        if self.nonempty:
            head = SYN + 0x4f8
            uc.mem_write(head, struct.pack('<QQ', head+0x30, head+0x30))

    def check(self, nonempty, timeout, ready, signal, wake):
        self.nonempty = nonempty
        return self.run_case(24, timeout, ready, signal, wake)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for n in ('stock', 'candidate'):
        p.add_argument('--'+n, type=Path, required=True)
    a = p.parse_args()
    count = 0
    old, new = (Queue(path) for path in (a.stock, a.candidate))
    for pattern, fail, success, length in itertools.product((0, 2, 3), (-1, 0, 3, 255), (0, 1), (1, 256)):
        for m in (old, new):
            m.success = success
        x, y = (m.exercise((length, 256, 0, pattern, fail, 0)) for m in (old, new))
        if x != y:
            raise AssertionError(('queue', pattern, fail, success, length, x, y))
        count += 1
    old, new = (Wait(path) for path in (a.stock, a.candidate))
    for case in itertools.product((False, True), (0, 1, 10, 1000), (0, 1), (False, True), (False, True)):
        x, y = (m.check(*case) for m in (old, new))
        if x != y:
            raise AssertionError(('wait', case, x, y))
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope='Queued callbacks and frame wait boundaries modeled.'), indent=2))


if __name__ == '__main__':
    main()
