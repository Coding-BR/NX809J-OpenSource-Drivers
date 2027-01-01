#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare boot configuration locations across protocol revisions."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_zte_tpd_flash_read_boot import ReadBoot


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    old, new = (ReadBoot(path, 'syna_tcm_read_flash_boot_config')
                for path in (a.stock, a.candidate))
    # The last two cases exercise u32 multiplication wrap with bounded reads.
    layouts = (
        (((0x102, 2), (0x304, 3)), 4),
        (((0, 3), (0x1234, 1)), 8),
        (((0x1234, 1), (0x2345, 0)), 2),
        (((0x1234, 0), (0, 2)), 4),
        (((2, 2), (3, 1)), 0),
        (((2, 2), (1, 2)), 0x80000001),
        (((1, 4), (2, 4)), 0x40000000),
    )
    count = reads = 0
    base = dict(start=1, blocks=1, boot=True, device=True, access=True, buffer=True)
    for version, mode, layout, cap, fail, result, delay in itertools.product(
            (0, 1, 2, 3, 4), (1, 11), layouts, (0, 4, 16, 32),
            (False, True), (-5, 0, 1), (0, 100)):
        locations, block = layout
        case = dict(base, version=version, mode=mode, locations=locations, block=block,
                    capacity=cap, fail=fail, read=result, delay=delay)
        x, y = old.run_case(case), new.run_case(case)
        if x != y:
            raise AssertionError((case, x[:4], y[:4]))
        count += 1
        reads += any(call[0] == 'read' for call in x[1])
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, read_cases=reads,
                          device_access=False,
                          scope='Distinct v1/v3 locations, bounded allocation and read results.'), indent=2))
    if not reads:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
