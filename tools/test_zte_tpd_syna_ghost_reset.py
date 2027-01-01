#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the Synaptics ghost-reset sequence with modeled kernel calls."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from unicorn import arm64_const as arm
from test_zte_tpd_gestures import Touch, DEVICE, INPUT, STACK, STOP

TCM, HW, OTHER_HW, OTHER_TCM = INPUT, INPUT + 0x1000, INPUT + 0x2000, INPUT + 0x3000


class Reset(Touch):
    functions = ('syna_ghost_check_reset',)
    services = dict.fromkeys(('syna_dev_free_input_events', 'syna_spi_hw_reset',
                              'syna_recovery_game_mode_after_reset',
                              'syna_dev_set_screen_on_fp_mode', '_printk'), 0)

    def __init__(self, path):
        super().__init__(path)
        self.uc.mem_map(INPUT, 0x4000)

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(2))
        result = 0
        if name == 'syna_dev_free_input_events':
            self.calls.append((name, x))
            if self.change:
                uc.mem_write(TCM + 0x270, struct.pack('<Q', OTHER_HW))
                uc.mem_write(DEVICE + 0xdb8, struct.pack('<Q', OTHER_TCM))
        elif name == 'syna_spi_hw_reset':
            self.calls.append((name, x))
        elif name == 'syna_recovery_game_mode_after_reset':
            self.calls.append((name, x))
            result = self.status
        elif name == 'syna_dev_set_screen_on_fp_mode':
            self.calls.append((name, x, y & 0xffffffff))
            result = self.status
        elif name != '_printk':
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run_case(self, change, status, hw):
        uc = self.uc
        self.calls.clear()
        self.change, self.status = change, status
        uc.mem_write(DEVICE, bytes(8192))
        uc.mem_write(INPUT, bytes(0x4000))
        uc.mem_write(DEVICE + 0xdb8, struct.pack('<Q', TCM))
        uc.mem_write(TCM + 0x270, struct.pack('<Q', hw))
        uc.reg_write(arm.UC_ARM64_REG_X0, DEVICE)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
        uc.emu_start(self.fn['syna_ghost_check_reset'][0], STOP, count=4000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Reset sequence did not return')
        return uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = Reset(a.stock), Reset(a.candidate)
    passed = count = 0
    failures = []
    for case in itertools.product((False, True), (-22, 0, 1), (HW, OTHER_HW)):
        x, y = stock.run_case(*case), candidate.run_case(*case)
        count += 1
        if x == y:
            passed += 1
        else:
            failures.append({'case': case, 'stock': x, 'candidate': y})
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=passed, match=passed == count,
                          examples=failures, device_access=False,
                          scope='Modeled reset call order, cached context and ignored return values.'), indent=2))
    return 0 if passed == count else 1


if __name__ == '__main__':
    raise SystemExit(main())
