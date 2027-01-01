#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare bit fields for TouchComm opcodes 5 and 6 in ARM64 emulation."""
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
    patterns = (bytes(range(16)), b'\xff' * 16, bytes.fromhex('a5c3f00f') * 4)
    count = 0
    for width, offset, length, data in itertools.product(
            (*range(33), 33, 255), range(16), (0, 1, 4, 8), patterns):
        fmt = bytes((5, width, 6, (width * 7 + 3) % 33, 0))
        case = (fmt, data, length, 1, 0, offset, True)
        x, y = old.exercise(case), new.exercise(case)
        if x != y:
            raise AssertionError((width, offset, length, data.hex(), x[0], y[0],
                                  [i for i, (v, w) in enumerate(zip(x[1], y[1])) if v != w]))
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope='Opcodes 5 and 6, bit widths, offsets, truncated reports and invalid widths.'),
                     indent=2))


if __name__ == '__main__':
    main()
