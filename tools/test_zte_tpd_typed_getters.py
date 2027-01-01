#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare Synaptics getter state copies against the stock ARM64 module."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import struct

from unicorn import arm64_const as arm
from test_zte_tpd_gestures import Touch, DEVICE, INPUT, STACK, STOP

# Stock destination offset, source offset, and copy width.
COPIES = {
 'wakegesture': (0, 1476, 4), 'rotation_limit_level': (12, 1548, 4),
 'sensibility_level': (64, 1532, 1), 'singlefpgesture': (1100, 1464, 4),
 'singleaodgesture': (1104, 1460, 4), 'singlegamegesture': (1108, 1464, 4),
 'one_key': (1112, 1492, 4), 'play_game': (1116, 1500, 4),
 'frame_data': (1120, 1504, 4), 'tp_report_rate': (1124, 1528, 4),
 'follow_hand_level': (1128, 1536, 4), 'stability_level': (1132, 1540, 4),
 'palm_mode': (1144, 1508, 4), 'fake_sleep': (1152, 1512, 4),
 'screen_off_awake': (1156, 1520, 4),
}


class Getters(Touch):
    functions = tuple('tpd_get_' + name for name in COPIES)
    services = {'_printk': 0}

    def __init__(self, path):
        super().__init__(path)
        self.uc.mem_map(INPUT, 4096)

    def service(self, uc, pc, size, ctx):
        if self.stubs[pc] != '_printk':
            raise ValueError(self.stubs[pc])
        uc.reg_write(arm.UC_ARM64_REG_X0, 0)

    def run_case(self, name, device, tcm):
        uc = self.uc
        uc.mem_write(DEVICE, device)
        uc.mem_write(INPUT, tcm)
        uc.reg_write(arm.UC_ARM64_REG_X0, DEVICE)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
        uc.emu_start(self.fn['tpd_get_' + name][0], STOP, count=4000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError(name + ' did not return')
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff,
                bytes(uc.mem_read(DEVICE, len(device))), bytes(uc.mem_read(INPUT, len(tcm))))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = Getters(a.stock), Getters(a.candidate)
    rng = random.Random(809123)
    passed, cases, failures = 0, {}, []
    for name, (dest, source, width) in COPIES.items():
        cases[name] = 0
        for n in range(200):
            device, tcm = bytearray(rng.randbytes(8192)), rng.randbytes(4096)
            struct.pack_into('<Q', device, 0xdb8, INPUT)
            device = bytes(device)
            expected = bytearray(device)
            expected[dest:dest + width] = tcm[source:source + width]
            x, y = stock.run_case(name, device, tcm), candidate.run_case(name, device, tcm)
            ok = x == y and x == (0, bytes(expected), tcm)
            cases[name] += 1
            passed += ok
            if not ok and len(failures) < 5:
                failures.append({'name': name, 'case': n, 'stock_return': x[0],
                                 'candidate_return': y[0], 'state_equal': x == y})
    count = sum(cases.values())
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=passed, match=passed == count, cases=cases,
                          examples=failures, device_access=False,
                          scope='Synthetic getter copies and return values. Log output is not compared.'), indent=2))
    return 0 if passed == count else 1


if __name__ == '__main__':
    raise SystemExit(main())
