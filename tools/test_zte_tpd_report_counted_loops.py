#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare structured TouchComm counted loops against the stock ARM64 parser."""
import argparse
import hashlib
import json
from pathlib import Path
import random

from test_zte_tpd_touch_parser import TouchParser


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = TouchParser(args.stock), TouchParser(args.candidate)
    rng = random.Random(809123)
    globals_ = (5, 15, 17, 18, 19, 20, 21, 22, 23, 25, 26, 28, 29, 30)
    widths = (1, 4, 8, 12, 16, 32)
    count = 1200
    for case in range(count):
        objects = rng.randint(1, 3)
        fmt = bytearray()
        bits = pos = 0

        def field(op, width, value=None):
            nonlocal bits, pos
            fmt.extend((op, width))
            if value is None:
                value = rng.getrandbits(width)
            bits |= (value & ((1 << width) - 1)) << pos
            pos += width

        def align():
            nonlocal pos
            pos = (pos + 7) & ~7

        field(24, 4, objects)
        for _ in range(rng.randrange(3)):
            field(rng.choice(globals_), rng.choice(widths))
        fmt.append(1)
        loop_start = len(fmt)
        fields = [(rng.randrange(7, 15), rng.choice(widths))
                  for _ in range(rng.randint(1, 5))]
        aligned = bool(rng.randrange(2))
        for obj in range(objects):
            for op, width in fields:
                if obj:
                    bits |= rng.getrandbits(width) << pos
                    pos += width
                else:
                    field(op, width)
            if aligned:
                if not obj:
                    fmt.append(4)
                align()
        fmt.append(3)
        for _ in range(rng.randrange(3)):
            field(rng.choice(globals_), rng.choice(widths))
        fmt.append(0)
        data = bits.to_bytes((pos + 7) // 8, 'little') + bytes(8)
        vector = (bytes(fmt), data, len(data), objects, 0, 0, True, loop_start)
        a, b = stock.exercise(vector), candidate.exercise(vector)
        if a != b:
            raise AssertionError(f'case {case}, format {fmt.hex()}, data {data.hex()}, '
                                 f'results {a[0]} / {b[0]}')
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope='Seeded counted loops with mixed fields, alignment and trailing fields.'),
                     indent=2))


if __name__ == '__main__':
    main()
