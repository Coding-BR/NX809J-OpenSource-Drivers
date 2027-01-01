#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare simple Synaptics setter state and global updates in ARM64 emulation."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import random
import struct

from unicorn import arm64_const as arm
from test_zte_tpd_gestures import Touch, DEVICE, INPUT, STACK, STOP

NAMES = ('tpd_set_one_key', 'tpd_enable_wakegesture', 'tpd_set_singleaodgesture',
         'tpd_set_singlefpgesture', 'tpd_set_singlegamegesture', 'tpd_set_fake_sleep',
         'tpd_set_screen_off_awake')
GLOBALS = ('is_fake_sleep_mode', 'is_screen_off_awake_mode')


class Setters(Touch):
    functions = NAMES
    services = {'_printk': 0}
    extra_data = GLOBALS

    def __init__(self, path):
        super().__init__(path)
        self.uc.mem_map(INPUT, 4096)

    def service(self, uc, pc, size, ctx):
        if self.stubs[pc] != '_printk':
            raise ValueError(self.stubs[pc])
        uc.reg_write(arm.UC_ARM64_REG_X0, 0)

    def run_case(self, name, value, power, present, device, tcm):
        uc = self.uc
        device = bytearray(device)
        struct.pack_into('<Q', device, 0xdb8, INPUT if present else 0)
        tcm = bytearray(tcm)
        struct.pack_into('<I', tcm, 0x57c, power)
        uc.mem_write(DEVICE, bytes(device))
        uc.mem_write(INPUT, bytes(tcm))
        for i, name_ in enumerate(GLOBALS):
            uc.mem_write(self.symbols[name_], struct.pack('<I', 0x12345678 + i))
        uc.reg_write(arm.UC_ARM64_REG_X0, DEVICE)
        uc.reg_write(arm.UC_ARM64_REG_X1, value & 0xffffffff)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
        uc.emu_start(self.fn[name][0], STOP, count=4000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError(name + ' did not return')
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff,
                bytes(uc.mem_read(DEVICE, len(device))), bytes(uc.mem_read(INPUT, len(tcm))),
                tuple(bytes(uc.mem_read(self.symbols[n], 4)) for n in GLOBALS))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = Setters(a.stock), Setters(a.candidate)
    rng = random.Random(809123)
    count = passed = 0
    failures, cases = [], {}
    for name, value, power, n in itertools.product(NAMES, (-2147483648, -1, 0, 1, 2, 2147483647),
                                                   (0, 1, 2, 0xffffffff), range(4)):
        for present in ((False, True) if name == 'tpd_set_one_key' else (True,)):
            device, tcm = rng.randbytes(8192), rng.randbytes(4096)
            args = name, value, power, present, device, tcm
            x, y = stock.run_case(*args), candidate.run_case(*args)
            count += 1
            cases[name] = cases.get(name, 0) + 1
            if x == y:
                passed += 1
            elif len(failures) < 5:
                failures.append({'name': name, 'value': value, 'power': power, 'present': present,
                                 'stock_return': x[0], 'candidate_return': y[0]})
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=passed, match=count == passed, cases=cases,
                          examples=failures, device_access=False,
                          scope='Synthetic setter state and globals. Log output is not compared.'), indent=2))
    return 0 if count == passed else 1


if __name__ == '__main__':
    raise SystemExit(main())
