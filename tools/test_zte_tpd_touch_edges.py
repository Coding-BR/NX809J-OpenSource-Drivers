#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare frame capture limits and early exits in the touch report handler."""
import argparse
import collections
import hashlib
import itertools
import json
from pathlib import Path
import struct

from unicorn import arm64_const as arm
from test_zte_tpd_touch_events import TouchEvents, CTX, DEV, INPUT
from test_zte_tpd_gestures import STACK, STOP

PAYLOAD, FRAME, SIZE = 0xd00000, 0xe00000, 0x40000


class TouchEdges(TouchEvents):
    def __init__(self, path):
        super().__init__(path)
        self.uc.mem_map(PAYLOAD, SIZE)
        self.uc.mem_map(FRAME, SIZE)
        self.uc.mem_write(PAYLOAD, bytes(range(256))*(SIZE//256))

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        if name == 'memcpy':
            dst, src, length = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(3))
            if length > 204800 or dst != FRAME or src != PAYLOAD:
                raise ValueError('Unexpected frame copy')
            if length:
                uc.mem_write(dst, bytes(uc.mem_read(src, length)))
            self.calls.append(('memcpy', length))
            uc.reg_write(arm.UC_ARM64_REG_X0, dst)
        elif name == 'syna_tcm_parse_touch_report':
            a, b, length, out = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(4))
            self.calls.append((name, a == DEV, b == PAYLOAD, length & 0xffffffff, out == CTX+16))
            uc.reg_write(arm.UC_ARM64_REG_X0, 0)
        else:
            super().service(uc, pc, size, ctx)

    def exercise_edge(self, case):
        length, code, context, input_present, capture, power, awake = case
        uc = self.uc
        self.calls = []
        uc.mem_write(CTX, bytes(0x10000))
        uc.mem_write(CTX+0x710, struct.pack('<Q', 0x12345678))
        uc.mem_write(FRAME, b'\xa5'*SIZE)
        def put(address, format_, *values):
            uc.mem_write(address, struct.pack(format_, *values))
        put(CTX, '<Q', DEV)
        put(DEV+24, '<I', 0)
        put(CTX+944, '<Q', INPUT if input_present else 0)
        put(CTX+900, '<I', power)
        put(CTX+1412, '<B', awake)
        put(CTX+1504, '<I', capture)
        put(CTX+1120, '<Q', FRAME)
        for reg, value in ((arm.UC_ARM64_REG_X0, code), (arm.UC_ARM64_REG_X1, PAYLOAD),
                           (arm.UC_ARM64_REG_X2, length), (arm.UC_ARM64_REG_X3, CTX if context else 0),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK+0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn[self.functions[0]][0], STOP, count=40000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Touch handler did not return')
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                bytes(uc.mem_read(CTX+1080, 4)), bytes(uc.mem_read(CTX+1128, 4)),
                hashlib.sha256(uc.mem_read(FRAME, SIZE)).hexdigest())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--'+name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = TouchEdges(a.stock), TouchEdges(a.candidate)
    count, failed, examples, copies = 0, 0, [], collections.Counter()
    for case in itertools.product((0, 1, 204799, 204800, 204801, 260000), (0, 17, 18),
                                  (False, True), (False, True), (0, 1), (0, 1), (0, 1)):
        x, y = stock.exercise_edge(case), candidate.exercise_edge(case)
        count += 1
        copies.update(str(c[1]) for c in x[1] if c[0] == 'memcpy')
        if x != y:
            failed += 1
            if len(examples) < 3:
                examples.append(dict(case=case, stock_result=x[0], candidate_result=y[0],
                                     calls_match=x[1] == y[1], frame_match=x[-1] == y[-1]))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-failed, match=not failed,
                          copy_lengths=dict(copies), examples=examples, device_access=False,
                          scope='Frame capture bounds, invalid report codes and early exits with simulated services'),
                     indent=2))
    if failed or not all(str(n) in copies for n in (0, 1, 204799, 204800)):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
