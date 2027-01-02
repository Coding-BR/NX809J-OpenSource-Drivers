#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare queued frame copies using modeled user-copy and IRQ services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_zte_tpd_frame_consume import Consume


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        parser.add_argument('--' + name, required=True, type=Path)
    args = parser.parse_args()
    stock, candidate = Consume(args.stock), Consume(args.candidate)
    count = 0
    for size, extra, remainder, irq, callback in itertools.product(
            (0, 1, 2, 3, 4, 7, 8, 12, 16, 24), (0, 1, 4), (0, 1, 3),
            (0, 1), (False, True)):
        case = (1, 1, size, size + extra, irq, callback, 2, remainder)
        old, new = (machine.check(*case) for machine in (stock, candidate))
        if old != new:
            raise AssertionError((case, old, new))
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope='Queued frame copies with modeled user copies and IRQ callbacks.'), indent=2))


if __name__ == '__main__':
    main()
