#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare frame traversal and callback arguments against both stock copies."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from unicorn import UC_HOOK_CODE
from test_zte_tpd_buffer_copy import BufferCopy, MEM, STACK, STOP, arm

DATA, LIMIT, CALLBACK = MEM+0x1000, MEM+0x4000, MEM+0x8000


class FrameBounds(BufferCopy):
    def __init__(self, path, index, symbol):
        super().__init__(path, index, symbol)
        self.uc.mem_write(CALLBACK-4, struct.pack('<II', 0xa33285f2, 0xd65f03c0))
        self.uc.hook_add(UC_HOOK_CODE, self.callback, begin=CALLBACK, end=CALLBACK)

    def callback(self, uc, pc, size, ctx):
        a, b, col, row = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(4))
        self.calls.append(('check', a-DATA, b-LIMIT, col, row))
        uc.reg_write(arm.UC_ARM64_REG_X0, int((col+row) % 3 != 1))

    def service(self, uc, pc, size, ctx):
        if self.stubs[pc] != '_printk':
            raise ValueError(self.stubs[pc])
        fmt, name = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(2))
        string = lambda p: bytes(uc.mem_read(p, 256)).split(b'\0', 1)[0].decode()
        message = string(fmt)
        extra = tuple(uc.reg_read(arm.UC_ARM64_REG_X0+i) & 0xffffffff for i in (2, 3)) if '%d' in message else ()
        self.calls.append(('log', message, string(name), extra))
        uc.reg_write(arm.UC_ARM64_REG_X0, 0)

    def run(self, rows, columns, size, limit_size, present):
        uc = self.uc
        self.calls = []
        args = (DATA if present & 1 else 0, size, rows, columns & 0xffffffff,
                CALLBACK if present & 2 else 0, LIMIT if present & 4 else 0, limit_size)
        for i, val in enumerate(args):
            uc.reg_write(arm.UC_ARM64_REG_X0+i, val)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK+0xfff0)
        uc.emu_start(self.start, STOP, count=10000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Frame check did not return')
        return uc.reg_read(arm.UC_ARM64_REG_X0) & 0xff, self.calls.copy()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--'+name, type=Path, required=True)
    a = p.parse_args()
    count, failures = 0, []
    for index, symbol in enumerate(('syna_tcm_testing_check_frame_data',
                                    'syna_tcm_testing_check_frame_data_0')):
        old = FrameBounds(a.stock, index, 'syna_tcm_testing_check_frame_data')
        new = FrameBounds(a.candidate, 0, symbol)
        for case in itertools.product((0, 1, 2, 3, 0xffffffff), (-1, 0, 1, 3),
                                      (0, 2, 12, 24), (0, 2, 12, 24), range(8)):
            x, y = old.run(*case), new.run(*case)
            count += 1
            if x != y and len(failures) < 4:
                failures.append(dict(copy=index, case=case, stock=x, candidate=y))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-len(failures), match=not failures, failures=failures,
                          device_access=False, scope='Frame bounds, traversal and KCFI callback ABI'), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
