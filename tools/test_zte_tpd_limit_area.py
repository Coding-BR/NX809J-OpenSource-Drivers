#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare touch limit decisions at boundaries in ARM64 emulation."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from unicorn import arm64_const as arm
from test_zte_tpd_gestures import Touch, DEVICE, STACK, STOP, STRIDE, SLOTS


class LimitArea(Touch):
    functions = ('point_is_in_limit_area',)
    services = {'_printk': 0}

    def exercise(self, mode, geometry, flags, x, y):
        max_x, max_y, left, right, top, bottom, inset, y_start, wide_l, wide_r, enabled = geometry
        dev = bytearray(4096)
        struct.pack_into('<I', dev, 16, mode)
        dev[39:43] = bytes((left, right, top, bottom))
        struct.pack_into('<HH', dev, 44, inset, y_start)
        dev[52:57] = bytes((wide_l, wide_r, 0, 0, enabled))
        struct.pack_into('<HH', dev, 1090, max_x, max_y)
        points = bytearray(STRIDE * SLOTS)
        for i, value in enumerate(flags):
            points[i * STRIDE + 0x53] = value
        uc = self.uc
        uc.mem_write(DEVICE, bytes(dev))
        uc.mem_write(self.points, bytes(points))
        for reg, value in ((arm.UC_ARM64_REG_X0, x), (arm.UC_ARM64_REG_X1, y),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn[self.functions[0]][0], STOP, count=4000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Limit check did not return')
        return uc.reg_read(arm.UC_ARM64_REG_X0) & 0xff


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = LimitArea(args.stock), LimitArea(args.candidate)
    geometries = (
        (12159, 26879, 12, 14, 8, 10, 250, 12000, 30, 40, 1),
        (1080, 2400, 0, 0, 0, 0, 100, 1800, 50, 60, 0),
        (100, 80, 20, 30, 10, 12, 40, 50, 25, 30, 1),
        (0, 0, 255, 255, 255, 255, 65535, 65535, 255, 255, 1),
        (65535, 65535, 1, 255, 255, 1, 65535, 0, 255, 1, 1),
    )
    flags = [bytes(SLOTS)]
    for slot, value in ((0, 1), (4, 3), (8, 1), (9, 1), (9, 3), (9, 2)):
        f = bytearray(SLOTS)
        f[slot] = value
        flags.append(bytes(f))
    count = 0
    for mode, geo, active in itertools.product((0, 1, 2, 3, 4, 0xffffffff), geometries, flags):
        mx, my, l, r, t, b, inset, start, wl, wr, _ = geo
        xs = {0, 1, 65535, mx, l, l - 1, mx - r, mx - r + 1, inset,
              inset - 1, mx - inset, mx - inset + 1, 3 * wl // 2, mx - 3 * wr // 2}
        ys = {0, 1, 65535, my, t, t - 1, my - b, my - b + 1, start, start + 1}
        for x, y in itertools.product(sorted(n for n in xs if 0 <= n <= 65535),
                                      sorted(n for n in ys if 0 <= n <= 65535)):
            a, c = stock.exercise(mode, geo, active, x, y), candidate.exercise(mode, geo, active, x, y)
            if a != c:
                raise AssertionError((mode, geo, active.hex(), x, y, a, c))
            count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope='Rotation, edges, insets, contact flags and coordinate boundaries.'),
                     indent=2))


if __name__ == '__main__':
    main()
