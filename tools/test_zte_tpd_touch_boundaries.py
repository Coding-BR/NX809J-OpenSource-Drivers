#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare touch dispatch with previous contacts and boundary states."""
import argparse
import hashlib
import itertools
import json
import struct
from pathlib import Path

from test_zte_tpd_touch_events import TouchEvents


def cases():
    for pattern, previous, boot, one, width in itertools.product(
            (0, 1, 2, 3), (0, 1, 2, 6), (0, 4), (0, 1), (0, 30, 255, 1024)):
        yield (3, pattern, 0, one, 0, 0, 0, 0, -1), dict(
            previous=previous, boot=boot, width=width)
    for block, override, code, present, inp in itertools.product(
            (-1, 0, 1, 2), (0, 1), (0, 16, 17, 255), (False, True), (False, True)):
        yield (1, 1, 0, 0, 0, 0, 0, 0, -1), dict(
            block=block, override=override, code=code, context=present, input=inp)
    for length in (0, 1, 204799, 204800, 204801, 0xffffffff):
        yield (1, 1, 0, 0, 0, 0, 1, 0, -1), dict(big_length=length)
    for count, ignore, uevents, large in itertools.product(
            (0, 1, 3, 10), (-1, 0, 1, 3), (0, 2, 3), (0, 1)):
        yield (count, 2, 0, 0, 0, 0, 1, large, ignore), dict(
            previous=1, uevents=uevents)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = TouchEvents(a.stock), TouchEvents(a.candidate)
    count, failed, examples = 0, 0, []
    for case, options in cases():
        old, new = stock.exercise(case, options), candidate.exercise(case, options)
        count += 1
        if 'big_length' in options:
            expected = min(options['big_length'], 204800)
            for observed in (old, new):
                copies = [call for call in observed[1] if call[0] == 'memcpy']
                if copies != [('memcpy', True, True, expected)]:
                    raise AssertionError(('Unexpected frame copy', options, copies))
                if bytes.fromhex(observed[3]) != struct.pack('<I', expected):
                    raise AssertionError(('Unexpected frame length', options, observed[3]))
        if old != new:
            failed += 1
            if len(examples) < 5:
                examples.append(dict(case=case, options=options, stock=old[:2],
                                     candidate=new[:2], state_match=old[2:] == new[2:]))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-failed, match=failed == 0,
                          device_access=False, examples=examples,
                          scope='Previous contacts, boot mode, widths, blocked reports and '
                                'large-area notifications with simulated services.'), indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
