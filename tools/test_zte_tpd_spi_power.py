#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare ARM64 SPI power sequences with mocked kernel services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from unicorn import arm64_const as arm
from test_zte_tpd_gestures import Touch, DEVICE, STACK, STOP

TASK = 0xb00000
SERVICES = dict.fromkeys(('_printk', '__stack_chk_fail', 'regulator_enable',
                         'regulator_disable', 'gpio_to_desc', 'gpiod_set_raw_value',
                         'gpiod_direction_output_raw', 'msleep', 'usleep_range_state'), 0)


class Power(Touch):
    functions = ('syna_spi_power_on',)
    services = SERVICES

    def __init__(self, path):
        super().__init__(path)
        self.uc.mem_map(TASK, 4096)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, TASK)
        self.uc.mem_write(TASK + 0x710, struct.pack('<Q', 0x12345678))

    def service(self, uc, pc, size, context):
        name = self.stubs[pc]
        x, y, z = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
        result = 0
        if name == '__stack_chk_fail':
            raise ValueError('Stack check failed')
        if name == 'gpio_to_desc':
            result = 0x10000000 + x
        elif name in ('regulator_enable', 'regulator_disable', 'msleep'):
            self.calls.append((name, x))
        elif name in ('gpiod_set_raw_value', 'gpiod_direction_output_raw'):
            self.calls.append((name, x, y))
        elif name == 'usleep_range_state':
            self.calls.append((name, x, y, z))
        uc.reg_write(arm.UC_ARM64_REG_X0, result)

    def run(self, avdd, vdd, on, delay):
        hw = bytearray(0x190)
        for offset, value in ((0x100, vdd), (0x118, 31), (0x120, delay),
                              (0x124, delay + 1), (0x128, avdd), (0x140, 32),
                              (0x148, delay + 2), (0x14c, delay + 3),
                              (0x150, 1), (0xf0, 33)):
            struct.pack_into('<I', hw, offset, value)
        struct.pack_into('<Q', hw, 0x110, 0x123400)
        struct.pack_into('<Q', hw, 0x138, 0x234500)
        self.uc.mem_write(DEVICE, bytes(hw))
        self.calls.clear()
        for reg, value in ((arm.UC_ARM64_REG_X0, DEVICE), (arm.UC_ARM64_REG_X1, on),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            self.uc.reg_write(reg, value)
        self.uc.emu_start(self.fn['syna_spi_power_on'][0], STOP, count=3000)
        if self.uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Power callback did not return')
        return self.uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        parser.add_argument('--' + name, required=True, type=Path)
    args = parser.parse_args()
    stock, candidate = Power(args.stock), Power(args.candidate)
    failures = []
    cases = list(itertools.product(range(3), range(3), range(2), (0, 7)))
    for case in cases:
        old, new = stock.run(*case), candidate.run(*case)
        if old != new:
            failures.append(dict(case=case, stock=old, candidate=new))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          case_count=len(cases), passed=len(cases)-len(failures),
                          match=not failures, failures=failures, device_access=False,
                          scope='Valid regulator pointers, successful kernel services and positive GPIOs'), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
