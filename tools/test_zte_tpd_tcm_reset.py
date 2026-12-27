#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare TouchComm reset callbacks with simulated transport and recovery."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from unicorn import arm64_const as arm
from test_zte_tpd_gestures import Touch, STACK, STUB, STOP

TASK = 0xb00000
DEV, PLATFORM, CONTEXT = (TASK + offset for offset in (0x2000, 0x5000, 0x6000))
WRITE, CHECK, POST = (STUB + offset for offset in (0x800, 0x900, 0xa00))


class Reset(Touch):
    functions = ('syna_tcm_reset',)
    services = {'_printk': 0}
    extra_sections = (('.rodata', 0xc00000),)

    def __init__(self, path):
        super().__init__(path)
        self.uc.mem_map(TASK, 0x10000)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, TASK)
        self.uc.mem_write(TASK + 0x710, struct.pack('<Q', 0x12345678))
        for address, prefix in ((WRITE, 0x24203a8e), (CHECK, 0xd57a6509), (POST, 0xc069e464)):
            self.uc.mem_write(address - 4, struct.pack('<II', prefix, 0xd65f03c0))

    def service(self, uc, pc, size, context):
        if pc == WRITE:
            args = tuple(uc.reg_read(getattr(arm, 'UC_ARM64_REG_X' + str(i))) for i in range(6))
            self.calls.append(('write', *args))
            result = self.write_result
        elif pc == CHECK:
            self.calls.append(('check', uc.reg_read(arm.UC_ARM64_REG_X0)))
            result = self.check_result
        elif pc == POST:
            self.calls.append(('post', uc.reg_read(arm.UC_ARM64_REG_X0)))
            result = self.post_result
        else:
            if self.stubs[pc] != '_printk':
                raise ValueError(self.stubs[pc])
            result = 0
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run(self, delay, flags, timing, write, check_present, post_present, post, null, check):
        uc = self.uc
        self.calls = []
        self.write_result, self.check_result, self.post_result = write, check, post
        uc.mem_write(DEV, bytes(0x3000))
        uc.mem_write(DEV + 0x48, struct.pack('<Q', PLATFORM))
        uc.mem_write(PLATFORM + 0x14, bytes((flags,)))
        uc.mem_write(DEV + 0x1ec, struct.pack('<I', timing))
        uc.mem_write(DEV + 0x398, struct.pack('<Q', WRITE))
        uc.mem_write(DEV + 0x3b0, struct.pack('<Q', CHECK if check_present else 0))
        uc.mem_write(DEV + 0x23d8, struct.pack('<QQ', CONTEXT, POST if post_present else 0))
        uc.mem_write(DEV + 0x81, bytes((1,)))
        for reg, value in ((arm.UC_ARM64_REG_X0, 0 if null else DEV), (arm.UC_ARM64_REG_X1, delay),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn['syna_tcm_reset'][0], STOP, count=3000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Reset did not return')
        return uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls, uc.mem_read(DEV + 9, 1)[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        parser.add_argument('--' + name, required=True, type=Path)
    args = parser.parse_args()
    stock, candidate = Reset(args.stock), Reset(args.candidate)
    cases = itertools.product((0, 1, 20), (0, 1), (0, 10), (0, -5), (False, True),
                              (False, True), (0, -5), (False, True), (0, -5))
    failures, count = [], 0
    for case in cases:
        count += 1
        old, new = stock.run(*case), candidate.run(*case)
        if old != new:
            failures.append(dict(case=case, stock=old, candidate=new))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          match=not failures, passed=count-len(failures), case_count=count,
                          failures=failures[:8], device_access=False,
                          scope='Reset timing, command, size check and post-reset callbacks'), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
