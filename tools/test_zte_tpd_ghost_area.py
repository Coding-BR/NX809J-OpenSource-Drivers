#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the ghost contact area decision against the stock ARM64 function."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from unicorn import arm64_const as arm
from test_zte_tpd_gestures import Touch, DEVICE, STACK, STOP


class GhostArea(Touch):
    functions = ('ghost_check_area',)
    services = {'_printk': 0}

    def exercise(self, mode, bounds, margins, x, y):
        dev = bytearray(4096)
        struct.pack_into('<I', dev, 16, mode & 0xffffffff)
        struct.pack_into('<HH', dev, 1090, *bounds)
        struct.pack_into('<iii', dev, 1180, *margins)
        point = bytearray(0x88)
        struct.pack_into('<ii', point, 0x18, x, y)
        uc = self.uc
        uc.mem_write(DEVICE, bytes(dev))
        uc.mem_write(self.points, bytes(point))
        for reg, value in ((arm.UC_ARM64_REG_X0, self.points),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn[self.functions[0]][0], STOP, count=4000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Ghost area check did not return')
        return uc.reg_read(arm.UC_ARM64_REG_X0) & 0xff


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = GhostArea(a.stock), GhostArea(a.candidate)
    bounds_set = ((12159, 26879), (1080, 2400), (100, 80), (0, 0), (65535, 65535))
    margins_set = ((0, 0, 0), (1, 2, 3), (10, 20, 30), (255, 100, 500),
                   (65535, 1, 2), (-1, 20, 30), (10, -1, 30), (10, 20, -1))
    count = 0
    for mode, bounds, margins in itertools.product((-1, 0, 1, 2, 3, 4), bounds_set, margins_set):
        mx, my = bounds
        xs = {0, 1, mx, mx-1, mx+1, 65535}
        ys = {0, 1, my, my-1, my+1, 65535}
        for m in margins:
            xs.update((m-1, m, m+1, mx-m-1, mx-m, mx-m+1))
            ys.update((m-1, m, m+1, my-m-1, my-m, my-m+1))
        for x, y in itertools.product(sorted(v for v in xs if 0 <= v <= 65535),
                                      sorted(v for v in ys if 0 <= v <= 65535)):
            s, c = stock.exercise(mode, bounds, margins, x, y), candidate.exercise(mode, bounds, margins, x, y)
            if s != c:
                raise AssertionError((mode, bounds, margins, x, y, s, c))
            count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope='Rotation and margin boundaries for ghost contact decisions.'),
                     indent=2))


if __name__ == '__main__':
    main()
