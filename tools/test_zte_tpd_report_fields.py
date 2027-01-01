#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare touch object fields and loop handling for opcodes 7 through 14."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_zte_tpd_touch_parser import TouchParser


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    old, new = TouchParser(a.stock), TouchParser(a.candidate)
    count = loops = 0

    def compare(case):
        x, y = old.exercise(case), new.exercise(case)
        if x != y:
            raise AssertionError((case[0].hex(), case[2:], x[0], y[0],
                                  [i for i, (v, w) in enumerate(zip(x[1], y[1])) if v != w]))

    for op, width, offset, length, data in itertools.product(
            range(7, 15), (*range(33), 33, 255), range(8), (0, 1, 4, 16),
            (bytes(range(32)), b'\xff' * 32, bytes.fromhex('a5c3f00f') * 8)):
        compare((bytes((op, width, 0)), data, length, 3, 0, offset, True))
        count += 1
    for op, width, offset, pattern in itertools.product(range(7, 15), (1, 4, 8, 16, 32),
                                                         (0, 3, 7), (0, 1)):
        bits, pos = 0, offset
        for index in range(3):
            bits |= index << pos
            pos += 4
            bits |= ((index * 37 + pattern * 13) & ((1 << width) - 1)) << pos
            pos += width
        data = bits.to_bytes(32, 'little')
        compare((bytes((1, 6, 4, op, width, 3, 0)), data, len(data), 3, 0, offset, True))
        loops += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count+loops, passed=count+loops, match=True,
                          single_cases=count, loop_cases=loops, device_access=False,
                          scope='Touch object fields, widths, offsets, truncation and object loops.'), indent=2))


if __name__ == '__main__':
    main()
