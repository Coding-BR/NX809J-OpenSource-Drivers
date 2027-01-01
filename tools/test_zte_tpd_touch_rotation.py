#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare touch rotation state, wait timing and command results in ARM64 emulation."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from unicorn import arm64_const as arm
from test_zte_tpd_gestures import Touch, DEVICE, STACK, STOP


class TouchRotation(Touch):
    functions = ('tpd_set_display_rotation',)
    services = {'_printk': 0, 'msleep': 1, 'syna_dev_set_display_rotation': 3}

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        args = [uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3)]
        result = 0
        if name == 'msleep':
            self.sleeps += 1
            if self.sleeps == self.ready_after:
                uc.mem_write(DEVICE + 0x1000 + 0x57c, struct.pack('<I', 1))
            self.calls.append((name, args[0] & 0xffffffff))
        elif name == 'syna_dev_set_display_rotation':
            self.calls.append((name, args[0], args[1] & 0xffffffff, args[2] & 0xffffffff))
            result = self.command_result
        elif name != '_printk':
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def exercise(self, present, irq_id, irq_enabled, ready_after, rotation, command_result):
        uc = self.uc
        self.calls, self.sleeps = [], 0
        self.ready_after, self.command_result = ready_after, command_result
        syna, hw, tcm = DEVICE + 0x1000, DEVICE + 0x800, DEVICE + 0x1800
        mem = bytearray(8192)
        def put(fmt, address, *values):
            struct.pack_into(fmt, mem, address - DEVICE, *values)
        put('<Q', DEVICE + 0xdb8, syna if present else 0)
        put('<Q', syna, tcm)
        put('<Q', syna + 0x270, hw)
        put('<I', syna + 0x57c, 1 if ready_after == 0 else 0)
        put('<II', syna + 0x608, 456, 123)
        put('<I', hw + 0xb8, irq_id)
        put('<B', hw + 0xbc, irq_enabled)
        put('<I', tcm + 0x20c, 37)
        uc.mem_write(DEVICE, bytes(mem))
        for reg, value in ((arm.UC_ARM64_REG_X0, DEVICE),
                           (arm.UC_ARM64_REG_X1, rotation & 0xffffffff),
                           (arm.UC_ARM64_REG_X30, STOP),
                           (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn[self.functions[0]][0], STOP, count=4000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Rotation did not return')
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                bytes(uc.mem_read(DEVICE + 16, 4)), bytes(uc.mem_read(syna + 0x608, 8)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = TouchRotation(a.stock), TouchRotation(a.candidate)
    count = 0
    for case in itertools.product((False, True), (0, 1, 99), (0, 1, 2, 3),
                                  (0, 1, 2, 4, 5, 6), (-1, 0, 90, 270), (-5, 0, 7)):
        x, y = stock.exercise(*case), candidate.exercise(*case)
        if x != y:
            raise AssertionError((case, x, y))
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope='Mocked controller readiness, IRQ delay and rotation command results.'),
                     indent=2))


if __name__ == '__main__':
    main()
