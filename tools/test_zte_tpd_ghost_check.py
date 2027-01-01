#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the stock and candidate ghost detector with synthetic touch records."""
import argparse
from collections import Counter
import hashlib
import json
import random
from pathlib import Path
import re
import struct

from unicorn import arm64_const as arm
from test_zte_tpd_gestures import Touch, DEVICE, INPUT, STACK, STOP, STRIDE, SLOTS


class Ghost(Touch):
    functions = ('tp_ghost_check',)
    extra_sections = (('.codetag.alloc_tags', 0xb00000),)
    services = {name: 1 for name in ('vmalloc_noprof', 'vfree', 'snprintf',
                                    '_printk', 'tpd_zlog_record_notify')}

    def __init__(self, path):
        super().__init__(path)
        self.uc.mem_map(INPUT, 0x4000)
        self.fail_alloc = False

    def cstring(self, addr, limit=2048):
        data = bytearray()
        while len(data) < limit:
            size = min(limit - len(data), 4096 - (addr & 4095))
            chunk = bytes(self.uc.mem_read(addr, size))
            if b'\0' in chunk:
                data.extend(chunk.split(b'\0', 1)[0])
                return data.decode()
            data.extend(chunk)
            addr += size
        raise ValueError('Unterminated string')

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        regs = [uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(8)]
        result = 0
        if name == 'vmalloc_noprof':
            self.calls.append(('alloc', regs[0]))
            result = 0 if self.fail_alloc else INPUT
        elif name == 'vfree':
            if regs[0] != INPUT:
                raise ValueError('Unexpected allocation address')
            self.calls.append(('free', self.cstring(INPUT)))
        elif name == 'tpd_zlog_record_notify':
            self.calls.append(('notify', regs[0] & 0xffffffff))
        elif name == 'snprintf':
            dest, capacity, fmt = regs[:3]
            fmt = self.cstring(fmt)
            values = iter(regs[3:])
            def replace(match):
                spec = match.group()
                if spec == '%%':
                    return '%'
                value = next(values)
                if spec == '%s':
                    return self.cstring(value)
                value &= 0xffffffff
                return str(value - (1 << 32) if value & 0x80000000 else value)
            rendered = re.sub(r'%%|%[ds]', replace, fmt).encode()
            if capacity:
                uc.mem_write(dest, rendered[:capacity - 1] + b'\0')
            result = len(rendered)
        elif name != '_printk':
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result)

    def run_case(self, device, points, fail):
        uc = self.uc
        self.calls.clear()
        self.fail_alloc = fail
        uc.mem_write(DEVICE, device)
        uc.mem_write(self.points, points)
        uc.mem_write(INPUT, bytes(0x4000))
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
        uc.emu_start(self.fn['tp_ghost_check'][0], STOP, count=10000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Detector did not return')
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xff, self.calls.copy(),
                bytes(uc.mem_read(INPUT + 0x2000, 2048)))


def cases():
    rng = random.Random(809123)
    for n in range(6000):
        dev = bytearray(8192)
        count = rng.choice([0, 1, 2, 3, 5, 6, 9, 10, 0xffffffff])
        ignore = rng.choice([*range(10), 10, 0xffffffff])
        struct.pack_into('<I', dev, 0x48c, count)
        struct.pack_into('<I', dev, 0x498, ignore)
        dev[0x493] = rng.choice([0, 1, 3, 9, 255])
        dev[0x494] = rng.choice([0, 1, 3, 9, 255])
        if n % 3:
            struct.pack_into('<Q', dev, 0xbe8, INPUT + 0x2000)
        points = bytearray(STRIDE * SLOTS)
        for i in range(SLOTS):
            off = i * STRIDE
            for field in (0x18, 0x1c, 0x24, 0x28):
                struct.pack_into('<i', points, off + field, rng.randrange(-200, 30000))
            struct.pack_into('<HH', points, off + 0x5c,
                             rng.choice([0, 0, 1, 2, 3, 8, 255, 65535]),
                             rng.choice([0, 0, 0, 1, 2, 5, 20, 65535]))
        yield bytes(dev), bytes(points), n % 41 == 0

    # Exercise the cumulative threshold independently of the per-contact count.
    for n in range(3000):
        dev = bytearray(8192)
        count = rng.randrange(6, 11)
        threshold = rng.choice([1, 2, 3, 8, 255])
        struct.pack_into('<I', dev, 0x48c, count)
        struct.pack_into('<I', dev, 0x498, rng.choice([*range(10), 10, 0xffffffff]))
        dev[0x493] = dev[0x494] = threshold
        if n % 2:
            struct.pack_into('<Q', dev, 0xbe8, INPUT + 0x2000)
        points = bytearray(STRIDE * SLOTS)
        active = set(rng.sample(range(SLOTS), count))
        for i in range(SLOTS):
            off = i * STRIDE
            for field in (0x18, 0x1c, 0x24, 0x28):
                struct.pack_into('<i', points, off + field, rng.randrange(-200, 30000))
            ghost_count = rng.randrange(threshold)
            ghost_active = rng.choice([1, threshold, threshold + 1, 65535]) if i in active else 0
            struct.pack_into('<HH', points, off + 0x5c, ghost_count, ghost_active)
        yield bytes(dev), bytes(points), False


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--stock', type=Path, required=True)
    p.add_argument('--candidate', type=Path, required=True)
    a = p.parse_args()
    stock, candidate = Ghost(a.stock), Ghost(a.candidate)
    coverage, failures, passed = Counter(), [], 0
    for n, (dev, points, fail) in enumerate(cases()):
        x = stock.run_case(dev, points, fail)
        y = candidate.run_case(dev, points, fail)
        kind = 'allocation_failure' if fail else 'not_detected'
        if x[0]:
            message = next(call[1] for call in x[1] if call[0] == 'free')
            kind = 'multi_detected' if message.startswith('multi ghost') else 'single_detected'
        coverage[kind] += 1
        if x == y:
            passed += 1
        elif len(failures) < 5:
            failures.append({'case': n, 'stock_result': x[0], 'candidate_result': y[0],
                             'stock_calls': x[1], 'candidate_calls': y[1]})
    report = {'stock_sha256': hashlib.sha256(a.stock.read_bytes()).hexdigest(),
              'candidate_sha256': hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              'case_count': sum(coverage.values()), 'passed': passed,
              'match': passed == sum(coverage.values()), 'coverage': dict(coverage),
              'examples': failures, 'device_access': False,
              'scope': 'Seeded ghost detection, log content and notifications in ARM64 emulation.'}
    print(json.dumps(report, indent=2))
    return 0 if report['match'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
