#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the shared config buffer lifecycle and lock depth on both ioctls."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_config_reply import ConfigReply
from test_zte_tpd_config_apply import Apply


class Read(ConfigReply):
    def configure(self, uc, pc, size, ctx):
        super().configure(uc, pc, size, ctx)
        uc.mem_write(self.globals['qword_31698'], bytes([self.depth]))

    def check_depth(self, capacity, device, alloc, depth, length):
        self.depth = depth
        out = self.check(length, capacity, 1, 0, 4, 1, 0x123456789abcdef0, 0x3fc, device, alloc, False)
        return out, bytes(self.uc.mem_read(self.globals['qword_31698'], 8))


class Write(Apply):
    def configure(self, uc, pc, size, ctx):
        super().configure(uc, pc, size, ctx)
        uc.mem_write(self.globals['qword_31698'], bytes([self.depth]))

    def check_depth(self, capacity, device, alloc, depth, length, copy):
        self.depth = depth
        out = self.check(1, (8, 16), (32, 64), 0x301, 3, 0, 0, capacity, device, alloc, copy, length)
        return out, bytes(self.uc.mem_read(self.globals['qword_31698'], 8))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for n in ('stock', 'candidate'):
        p.add_argument('--'+n, type=Path, required=True)
    a = p.parse_args()
    pairs = [(cls(a.stock), cls(a.candidate)) for cls in (Read, Write)]
    count = 0
    for index, (old, new) in enumerate(pairs):
        for capacity, device, alloc, depth, length in itertools.product(
                (0, 20, 32), (0, 1, 2), (False, True), (0, 1, 254, 255), (19, 20)):
            for copy in ((False, True) if index else (False,)):
                args = (capacity, device, alloc, depth, length) + ((copy,) if index else ())
                x, y = (m.check_depth(*args) for m in (old, new))
                if x != y:
                    raise AssertionError((index, args, x[0][0][:2], y[0][0][:2], x[1].hex(), y[1].hex()))
                count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope='Shared buffer allocation, reuse, failure and lock-depth behavior modeled.'), indent=2))


if __name__ == '__main__':
    main()
