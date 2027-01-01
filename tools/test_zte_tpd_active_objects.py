#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare bounded active-contact reports with the stock ARM64 parser."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_touch_parser import TouchParser, MEM, DEV, CONFIG, DATA, OUTPUT, STACK, STOP, arm


class ActiveParser(TouchParser):
    def run_case(self, fmt, data, objects, loop_start):
        uc = self.uc
        uc.mem_write(MEM, bytes(0x10000))
        uc.mem_write(MEM + 0x710, struct.pack('<Q', 0x12345678))
        def put(address, format_, value):
            uc.mem_write(address, struct.pack(format_, value))
        put(DEV + 24, '<I', objects)
        put(DEV + 400, '<Q', CONFIG)
        put(DEV + 412, '<I', len(fmt))
        put(DEV + 472, '<I', loop_start)
        uc.mem_write(CONFIG, fmt)
        uc.mem_write(DATA, data)
        uc.mem_write(OUTPUT, b'\xa5' * 0x220)
        for reg, value in (
            (arm.UC_ARM64_REG_X0, DEV), (arm.UC_ARM64_REG_X1, DATA),
            (arm.UC_ARM64_REG_X2, len(data)), (arm.UC_ARM64_REG_X3, OUTPUT),
            (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0),
        ):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn[self.functions[0]][0], STOP, count=30000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Active report did not return')
        return uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, bytes(uc.mem_read(OUTPUT, 0x220))


def report(count, count_width, coord_width, align, reverse, pattern):
    fmt = bytes((0x18, count_width, 1, 6, 4, 7, 4, 8, coord_width,
                 9, coord_width, *((4,) if align else ()), 3, 0))
    bits = position = 0
    def append(value, width):
        nonlocal bits, position
        bits |= (value & ((1 << width) - 1)) << position
        position += width
    append(count, count_width)
    expected = []
    indices = list(range(count))
    if reverse:
        indices.reverse()
    for index in indices:
        status = (index + pattern) & 7
        x = (index * 123 + pattern * 7) & ((1 << coord_width) - 1)
        y = (index * 71 + pattern * 13) & ((1 << coord_width) - 1)
        append(index, 4)
        append(status, 4)
        append(x, coord_width)
        append(y, coord_width)
        if align:
            position = (position + 7) & ~7
        expected.append((index, status, x, y))
    return fmt, bits.to_bytes((position + 7) // 8 + 2, 'little'), expected


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = ActiveParser(a.stock), ActiveParser(a.candidate)
    count = failures = verified_contacts = boundary_cases = 0
    examples = []
    for objects, cw, width, align, reverse, pattern in itertools.product(
        (1, 2, 5, 10), (1, 2, 4, 8), (1, 4, 8, 12, 16, 32),
        (False, True), (False, True), (0, 1),
    ):
        for active in range(1, min(objects, (1 << cw) - 1) + 1):
            fmt, data, expected = report(active, cw, width, align, reverse, pattern)
            x, y = (parser.run_case(fmt, data, objects, 3) for parser in (stock, candidate))
            count += 1
            # Check that the stock actually decoded each intended contact.
            decoded = struct.unpack_from('<I', x[1], 4)[0] == active
            for index, status, cx, cy in expected:
                off = 8 + 52 * index
                decoded &= (x[1][off] == status and
                            struct.unpack_from('<II', x[1], off + 4) == (cx, cy))
            verified_contacts += len(expected) if decoded else 0
            if x != y or not decoded:
                failures += 1
                if len(examples) < 5:
                    examples.append(dict(objects=objects, active=active, count_width=cw,
                                         coord_width=width, align=align, reverse=reverse,
                                         pattern=pattern, stock_decoded=decoded,
                                         candidate_matches=x == y))
            # Compare exact-length and truncated packets without assuming the
            # stock parser's output on incomplete data.
            for cut in range(4):
                short = data[:max(0, len(data) - 2 - cut)]
                x, y = (parser.run_case(fmt, short, objects, 3) for parser in (stock, candidate))
                count += 1
                boundary_cases += 1
                if x != y:
                    failures += 1
                    if len(examples) < 5:
                        examples.append(dict(objects=objects, active=active, count_width=cw,
                                             coord_width=width, align=align, reverse=reverse,
                                             pattern=pattern, cut=cut, candidate_matches=False))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-failures, match=not failures,
                          verified_contacts=verified_contacts, boundary_cases=boundary_cases, examples=examples,
                          device_access=False, scope='Synthetic bounded active-contact reports'),
                     indent=2))
    if failures or not verified_contacts:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
