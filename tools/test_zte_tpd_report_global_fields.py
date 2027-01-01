#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare global TouchComm fields using the complete output layout."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_zte_tpd_touch_parser import TouchParser, OUTPUT


class GlobalFields(TouchParser):
    def exercise(self, case):
        result, _ = super().exercise(case)
        return result, bytes(self.uc.mem_read(OUTPUT, 0x260))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    old, new = GlobalFields(a.stock), GlobalFields(a.candidate)
    ops = (15, *range(17, 24), 25, 26, 28, 29, 30)
    count = 0

    def compare(case):
        x, y = old.exercise(case), new.exercise(case)
        if x != y:
            raise AssertionError((case[0].hex(), case[2:], x[0], y[0],
                                  [i for i, (v, w) in enumerate(zip(x[1], y[1])) if v != w]))

    for op, width, offset, length, data in itertools.product(
            ops, (*range(33), 33, 255), range(8), (0, 1, 4, 16),
            (bytes(range(32)), b'\xff' * 32, bytes.fromhex('a5c3f00f') * 8)):
        compare((bytes((op, width, 0)), data, length, 3, 0, offset, True))
        count += 1
    for width, offset in itertools.product((1, 3, 8, 16, 32), range(8)):
        fmt = bytes(x for op in ops for x in (op, width)) + b'\0'
        compare((fmt, bytes(range(64)), 64, 3, 0, offset, True))
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope='Global field widths, offsets, truncation and sequences.'), indent=2))


if __name__ == '__main__':
    main()
