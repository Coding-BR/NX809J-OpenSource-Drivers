#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare touch release, gesture timing and queued work in ARM64 emulation."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import random
import struct

from unicorn import arm64_const as arm
from test_zte_tpd_gestures import Touch, DEVICE, INPUT, STACK, STOP, TICKS, STRIDE, SLOTS


class ReleaseState(Touch):
    extra_data = ('is_fake_sleep_mode', 'is_screen_off_awake_mode')

    def exercise(self, vector):
        dev, points, tick, slot, fake, awake = vector
        uc = self.uc
        uc.mem_write(DEVICE, dev)
        uc.mem_write(self.points, points)
        uc.mem_write(TICKS, struct.pack('<Q', tick))
        uc.mem_write(self.symbols['is_fake_sleep_mode'], struct.pack('<I', fake))
        uc.mem_write(self.symbols['is_screen_off_awake_mode'], struct.pack('<I', awake))
        self.calls = []
        for reg, value in ((arm.UC_ARM64_REG_X0, INPUT), (arm.UC_ARM64_REG_X1, slot),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn['tpd_touch_release'][0], STOP, count=20000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Release did not return')
        return (self.calls.copy(), bytes(uc.mem_read(self.points, STRIDE * SLOTS)),
                bytes(uc.mem_read(DEVICE, len(dev))))


def vectors():
    rng = random.Random(809124)
    for _ in range(8000):
        dev = bytearray(4104)
        struct.pack_into('<I', dev, 16, rng.choice((0, 1, 2, 3)))
        dev[37] = rng.randrange(2)
        struct.pack_into('<H', dev, 60, rng.choice((0, 1, 50, 500)))
        struct.pack_into('<HH', dev, 1090, 1080, 2400)
        struct.pack_into('<I', dev, 1164, rng.randrange(1, 5))
        dev[1160] = rng.randrange(2)
        dev[1169:1174] = bytes(rng.choice((0, 10, 25, 35, 255)) for _ in range(5))
        struct.pack_into('<iii', dev, 1180, 10, 30, 50)
        struct.pack_into('<Q', dev, 0x4b0, DEVICE + 0x1c00)
        struct.pack_into('<Q', dev, 0x4b8, DEVICE + 0x1c08 if rng.randrange(2) else 0)
        tick, slot = 10000, rng.randrange(SLOTS)
        points = bytearray(STRIDE * SLOTS)
        for i in range(SLOTS):
            off = i * STRIDE
            x, y = rng.choice((1, 20, 100, 540, 1060)), rng.choice((1, 30, 1200, 2380))
            struct.pack_into('<iiBB', points, off, x, y, 8, 10)
            struct.pack_into('<ii', points, off + 0x18, x, y)
            struct.pack_into('<ii', points, off + 0x24, x + rng.choice((0, 49, 50)),
                             y + rng.choice((0, 49, 50)))
            struct.pack_into('<ii', points, off + 0x3c, x + rng.choice((0, 999, 1000)),
                             y + rng.choice((0, 999, 1000)))
            if i == slot:
                points[off + 0x50:off + 0x5b] = bytes(rng.randrange(2) for _ in range(11))
                points[off + 0x53] = rng.choice((0, 1, 1, 2))
            elif rng.randrange(15) == 0:
                points[off + 0x53] = 1
            struct.pack_into('<Q', points, off + 0x48, tick - rng.choice((0, 74, 75, 100)))
            struct.pack_into('<Q', points, off + 0x60, tick - rng.choice((0, 10, 37, 38, 100)))
            struct.pack_into('<Q', points, off + 0x70, rng.choice((0, tick - 1, tick - 100)))
            struct.pack_into('<Q', points, off + 0x80, INPUT)
        yield bytes(dev), bytes(points), tick, slot, rng.randrange(2), rng.randrange(2)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = ReleaseState(a.stock), ReleaseState(a.candidate)
    count = failed = 0
    examples = []
    coverage = Counter()
    for vector in vectors():
        x, y = stock.exercise(vector), candidate.exercise(vector)
        count += 1
        for call in x[0]:
            if call[0] == 'ufp_report_gesture_uevent':
                coverage[call[1]] += 1
            elif call[0] == 'queue_delayed_work_on':
                coverage['queue_delay_' + str(call[-1])] += 1
        if x != y:
            failed += 1
            if len(examples) < 5:
                examples.append(dict(case=count, input=list(vector[2:]), calls_equal=x[0] == y[0],
                    point_offsets=[i for i, (v, w) in enumerate(zip(x[1], y[1])) if v != w][:30],
                    device_offsets=[i for i, (v, w) in enumerate(zip(x[2], y[2])) if v != w][:30],
                    stock_calls=x[0][:20], candidate_calls=y[0][:20]))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-failed, match=not failed, examples=examples,
                          coverage=dict(coverage),
                          device_access=False, scope='Seeded release states, gesture timing and queued work.'), indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
