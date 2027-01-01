#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare level setters, command delays and modeled hardware callbacks."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import random
import struct

from unicorn import arm64_const as arm
from test_zte_tpd_gestures import Touch, DEVICE, INPUT, STACK, STOP

NAMES = ('tpd_set_tp_report_rate', 'tpd_set_follow_hand_level', 'tpd_set_stability_level',
         'tpd_set_sensibility_level', 'tpd_set_rotation_limit_level', 'tpd_set_play_game',
         'tpd_set_frame_data')
CALLS = ('syna_dev_set_tp_report_rate', 'syna_dev_set_follow_hand_level',
         'syna_dev_set_stability_level', 'syna_dev_set_sensibility_level',
         'syna_dev_set_display_rotation', 'syna_dev_set_play_game', 'syna_dev_get_frame_data',
         'zte_reset_frame_list')
TCM, HW, TDEV = INPUT, INPUT + 0x1000, INPUT + 0x2000


class Setters(Touch):
    functions = NAMES
    services = dict.fromkeys((*CALLS, '_printk'), 0)

    def __init__(self, path):
        super().__init__(path)
        self.uc.mem_map(INPUT, 0x4000)

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
        result = 0
        if name == 'zte_reset_frame_list':
            self.calls.append((name, x))
        elif name in CALLS:
            self.calls.append((name, x, y & 0xffffffff, z & 0xffffffff))
            result = self.status
        elif name != '_printk':
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run_case(self, name, value, power, irq, status, present, seed):
        uc = self.uc
        rng = random.Random(seed)
        device, tcm = bytearray(rng.randbytes(8192)), bytearray(rng.randbytes(4096))
        struct.pack_into('<Q', device, 0xdb8, TCM if present else 0)
        struct.pack_into('<Q', tcm, 0, TDEV)
        struct.pack_into('<Q', tcm, 0x270, HW)
        struct.pack_into('<I', tcm, 0x57c, power)
        if seed % 3 == 0:
            struct.pack_into('<I', tcm, 0x5dc, value & 0xffffffff)
        hw, tdev = bytearray(4096), bytearray(4096)
        struct.pack_into('<I', hw, 0xb8, irq // 2)
        hw[0xbc] = irq & 1
        struct.pack_into('<I', tdev, 0x20c, 0x12345678)
        uc.mem_write(DEVICE, bytes(device))
        uc.mem_write(TCM, bytes(tcm))
        uc.mem_write(HW, bytes(hw))
        uc.mem_write(TDEV, bytes(tdev))
        self.calls.clear()
        self.status = status
        if name == 'tpd_set_sensibility_level':
            value &= 0xff
        uc.reg_write(arm.UC_ARM64_REG_X0, DEVICE)
        uc.reg_write(arm.UC_ARM64_REG_X1, value & 0xffffffff)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
        uc.emu_start(self.fn[name][0], STOP, count=4000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError(name + ' did not return')
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                bytes(uc.mem_read(DEVICE, 8192)), bytes(uc.mem_read(TCM, 4096)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = Setters(a.stock), Setters(a.candidate)
    count = passed = callback_cases = 0
    failures, cases = [], {}
    for name, value, power, irq, status, present in itertools.product(
        NAMES, (-2147483648, -1, 0, 1, 3, 4, 255), (0, 1, 2), range(4), (-22, 0, 1), (False, True)
    ):
        args = name, value, power, irq, status, present, count
        x, y = stock.run_case(*args), candidate.run_case(*args)
        count += 1
        cases[name] = cases.get(name, 0) + 1
        callback_cases += bool(x[1])
        if x == y:
            passed += 1
        elif len(failures) < 5:
            failures.append({'case': args, 'stock_return': x[0], 'candidate_return': y[0],
                             'stock_calls': x[1], 'candidate_calls': y[1],
                             'device_equal': x[2] == y[2], 'tcm_equal': x[3] == y[3]})
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=passed, match=count == passed, cases=cases,
                          callback_cases=callback_cases, examples=failures, device_access=False,
                          scope='Modeled callbacks, delays, state and return values. Logs are not compared.'), indent=2))
    return 0 if count == passed else 1


if __name__ == '__main__':
    raise SystemExit(main())
