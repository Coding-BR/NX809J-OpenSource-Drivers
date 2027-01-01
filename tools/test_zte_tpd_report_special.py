#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare special touch, gesture and count opcodes with simulated reports."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_zte_tpd_report_global_fields import GlobalFields


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    old, new = GlobalFields(a.stock), GlobalFields(a.candidate)
    count = 0
    for op, width, offset, length, data, prefix in itertools.product(
            (0x10, 0x18, 0x1b), (*range(33), 33, 48, 64, 65, 255),
            range(16), (0, 1, 2, 4, 8, 16),
            (bytes(range(32)), bytes.fromhex('a5c3f00f') * 8), (False, True)):
        fmt = (bytes((5, 8)) if prefix else b'') + bytes((op, width, 0))
        # A zero object count jumps to the configured loop start. Point it
        # at the terminator for these standalone field cases.
        case = (fmt, data, length, 3, 0, offset, True, len(fmt) - 1)
        x, y = old.exercise(case), new.exercise(case)
        if x != y:
            raise AssertionError((fmt.hex(), offset, length, data.hex(), x[0], y[0],
                                  [i for i, (v, w) in enumerate(zip(x[1], y[1])) if v != w]))
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope='Special field and gesture fallback decoding, with no custom callbacks.'), indent=2))


if __name__ == '__main__':
    main()
