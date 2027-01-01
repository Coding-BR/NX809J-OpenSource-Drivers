#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare touch press state transitions and emitted events using seeded controller states."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import struct

from unicorn import arm64_const as arm
from test_zte_tpd_gestures import Touch, DEVICE, INPUT, STACK, STOP, TICKS, STRIDE, SLOTS


class PressState(Touch):
    def exercise(self, vector):
        dev, points, tick, x, y, slot, major, pressure = vector
        uc = self.uc
        uc.mem_write(DEVICE, dev)
        uc.mem_write(self.points, points)
        uc.mem_write(TICKS, struct.pack('<Q', tick))
        self.calls = []
        for reg, value in ((arm.UC_ARM64_REG_X0, INPUT), (arm.UC_ARM64_REG_X1, x),
                           (arm.UC_ARM64_REG_X2, y), (arm.UC_ARM64_REG_X3, slot),
                           (arm.UC_ARM64_REG_X4, major), (arm.UC_ARM64_REG_X5, pressure),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn['tpd_touch_press'][0], STOP, count=20000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Press did not return')
        return (self.calls.copy(), bytes(uc.mem_read(self.points, STRIDE * SLOTS)),
                bytes(uc.mem_read(DEVICE, len(dev))))


def vectors():
    rng = random.Random(80912345)
    for _ in range(6000):
        dev = bytearray(4104)
        mode, edge, jitter = rng.choice((0, 1, 2, 3, 4)), rng.randrange(2), rng.choice((0, 1, 10, 50))
        struct.pack_into('<I', dev, 16, mode)
        dev[36:38] = bytes((jitter, edge))
        dev[39:43] = bytes((12, 14, 8, 10))
        struct.pack_into('<HH', dev, 44, 100, 1200)
        dev[52:57] = bytes((30, 40, 20, 25, rng.randrange(2)))
        struct.pack_into('<HH', dev, 1090, 1080, 2400)
        struct.pack_into('<I', dev, 1164, rng.randrange(1, 5))
        tick = 10000
        slot = rng.randrange(SLOTS)
        points = bytearray(STRIDE * SLOTS)
        for i in range(SLOTS):
            off = i * STRIDE
            struct.pack_into('<iiBB', points, off, rng.choice((1, 15, 100, 540, 1060)),
                             rng.choice((1, 20, 1200, 2380)), 8, 10)
            struct.pack_into('<ii', points, off + 0x0c, 200, 300)
            struct.pack_into('<ii', points, off + 0x18, rng.choice((5, 100, 540, 1060)),
                             rng.choice((5, 100, 1200, 2380)))
            struct.pack_into('<ii', points, off + 0x30, 20, 30)
            points[off + 0x50] = rng.randrange(2) if i == slot else 0
            points[off + 0x51] = rng.randrange(2) if i == slot else 0
            points[off + 0x52] = rng.randrange(2) if i == slot else 0
            points[off + 0x53] = rng.randrange(2) if i == slot or rng.randrange(12) == 0 else 0
            points[off + 0x54] = rng.randrange(2) if i == slot else 0
            points[off + 0x55:off + 0x5b] = bytes(rng.randrange(2) for _ in range(6)) if i == slot else bytes(6)
            struct.pack_into('<QQ', points, off + 0x60, tick - rng.choice((0, 10, 30, 300)), tick - 300)
            struct.pack_into('<Q', points, off + 0x80, INPUT)
        x = rng.choice((0, 1, 11, 12, 29, 30, 100, 539, 540, 1040, 1066, 1079, 1080))
        y = rng.choice((0, 1, 8, 20, 100, 1200, 1201, 2390, 2400))
        yield bytes(dev), bytes(points), tick, x, y, slot, rng.choice((0, 8, 255)), rng.choice((0, 10, 255))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = PressState(a.stock), PressState(a.candidate)
    count = failed = 0
    examples = []
    for vector in vectors():
        x, y = stock.exercise(vector), candidate.exercise(vector)
        count += 1
        if x != y:
            failed += 1
            if len(examples) < 5:
                examples.append(dict(case=count, input=list(vector[2:]),
                    calls_equal=x[0] == y[0],
                    point_offsets=[i for i, (v, w) in enumerate(zip(x[1], y[1])) if v != w][:30],
                    device_offsets=[i for i, (v, w) in enumerate(zip(x[2], y[2])) if v != w][:30],
                    stock_calls=x[0][:15], candidate_calls=y[0][:15]))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-failed, match=not failed, examples=examples,
                          device_access=False, scope='Seeded synthetic contact states, edges and motion events.'), indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
