#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare touchscreen uevent selection with a mocked kernel emitter."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from test_zte_tpd_gestures import Touch, DEVICE, STACK, STOP, arm

MEM, PDEV = 0xb00000, 0xb01000


def cstring(uc, address):
    data = bytearray()
    for index in range(64):
        value = uc.mem_read(address+index, 1)[0]
        if not value:
            return data.decode('ascii')
        data.append(value)
    raise ValueError('Unterminated event string')


class Uevent(Touch):
    functions = ('tpd_report_uevent',)
    extra_data = ('tpd_cdev',)
    services = dict.fromkeys(('_printk', 'kobject_uevent_env', '__stack_chk_fail'), 0)

    def __init__(self, path):
        super().__init__(path)
        self.uc.mem_map(MEM, 0x10000)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, MEM)
        self.uc.mem_write(MEM+0x710, struct.pack('<Q', 0x12345678))

    def service(self, uc, pc, size, context):
        name = self.stubs[pc]
        if name == '__stack_chk_fail':
            raise ValueError('Stack check failed')
        if name == 'kobject_uevent_env':
            obj, action, env = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(3))
            first, end = struct.unpack('<QQ', uc.mem_read(env, 16))
            self.calls.append((obj, action, cstring(uc, first), end))
        elif name != '_printk':
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, 0)

    def run(self, value, missing=None):
        uc = self.uc
        self.calls = []
        uc.mem_write(DEVICE, bytes(8192))
        uc.mem_write(self.symbols['tpd_cdev'], struct.pack('<Q', 0 if missing == 'tpd' else DEVICE))
        uc.mem_write(DEVICE+0xdd0, struct.pack('<Q', 0 if missing == 'pdev' else PDEV))
        for reg, val in ((arm.UC_ARM64_REG_X0, value), (arm.UC_ARM64_REG_X30, STOP),
                         (arm.UC_ARM64_REG_SP, STACK+0x3ff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.fn['tpd_report_uevent'][0], STOP, count=5000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return self.calls.copy()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        parser.add_argument('--'+name, type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = Uevent(args.stock), Uevent(args.candidate)
    failures = [value for value in range(256) if stock.run(value) != candidate.run(value)]
    guards = [not candidate.run(value, missing) for value in (0, 1, 2) for missing in ('tpd', 'pdev')]
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          match=not failures, passed=256-len(failures), case_count=256,
                          failures=failures[:10], invalid_input_guards_passed=sum(guards),
                          invalid_input_guard_cases=len(guards), device_access=False,
                          scope='Uevent selection and null-device guards'), indent=2))
    if failures or not all(guards):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
