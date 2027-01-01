#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare bounded flash reads using a simulated TouchComm transport."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from unicorn import UC_HOOK_CODE
from test_zte_tpd_touch_parser import TouchParser, MEM, STACK, STOP, arm
from test_zte_tpd_touch_callbacks import CallbackParser, CALLBACK

TCM, TRANSPORT, SOURCE, DEST = (MEM + n for n in (0x2000, 0x5000, 0x6000, 0x7000))


class FlashRead(TouchParser):
    functions = ('syna_tcm_read_flash',)
    services = dict.fromkeys(('_printk', '__stack_chk_fail', 'memcpy'), 0)
    extra_data = ()
    extra_sections = ()

    def __init__(self, path):
        super().__init__(path)
        self.uc.hook_add(UC_HOOK_CODE, self.callback, begin=CALLBACK, end=CALLBACK)

    interrupt = CallbackParser.interrupt

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        if name == '__stack_chk_fail':
            raise ValueError('Stack check failed')
        x, y, n = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(3))
        if name == 'memcpy':
            if n > 256:
                raise ValueError('Unexpected copy size')
            if n:
                uc.mem_write(x, bytes(uc.mem_read(y, n)))
        uc.reg_write(arm.UC_ARM64_REG_X0, x if name == 'memcpy' else 0)

    def callback(self, uc, pc, size, ctx):
        args = [uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(6)]
        if args[0] != TCM or args[3] != 6:
            raise ValueError('Unexpected transport arguments')
        payload = bytes(uc.mem_read(args[2], 6))
        self.events.append((args[1] & 255, payload.hex(), args[3], args[4], args[5] & 0xffffffff))
        index = len(self.events) - 1
        if index > 100:
            raise ValueError('Too many chunks')
        result = -5 if self.fault == 'error' and index == 1 else 0
        if result == 0:
            size = min(self.length - self.offset, self.limit)
            put = lambda addr, fmt, val: uc.mem_write(addr, struct.pack(fmt, val))
            put(TCM + 0x148, '<Q', 0 if self.fault == 'null' else SOURCE)
            put(TCM + 0x150, '<I', 0 if self.fault == 'capacity' else 256)
            put(TCM + 0x154, '<I', size + (self.fault == 'short'))
            uc.mem_write(SOURCE, bytes((self.offset+i+17) & 255 for i in range(256)))
            self.offset += size
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffff)

    def run_case(self, length, max_read, state, mode, flags, delay, fault, address, present):
        uc = self.uc
        uc.mem_write(MEM, bytes(0x10000))
        uc.mem_write(MEM + 0x710, struct.pack('<Q', 0x12345678))
        uc.mem_write(CALLBACK-4, struct.pack('<II', 606091918, 0xd65f03c0))
        def put(addr, fmt, val):
            uc.mem_write(addr, struct.pack(fmt, val))
        put(TCM+8, '<B', state)
        put(TCM+9, '<B', mode)
        put(TCM+0x3c, '<I', max_read)
        put(TCM+0x48, '<Q', TRANSPORT)
        put(TRANSPORT+0x14, '<B', flags)
        put(TCM+0x20c, '<I', 23)
        put(TCM+0x398, '<Q', CALLBACK)
        uc.mem_write(DEST, b'\xa5'*256)
        self.events, self.trap, self.offset = [], None, 0
        self.length, self.fault = length, fault
        self.limit = (max_read-6) & 0xffffffff if state == 2 and max_read < length else length
        for i, value in enumerate((TCM, address, DEST if present else 0, length, delay)):
            uc.reg_write(arm.UC_ARM64_REG_X0+i, value)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK+0x3ff0)
        uc.emu_start(self.fn[self.functions[0]][0], STOP, count=50000)
        if self.trap or uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Flash read did not return')
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff,
                tuple(self.events), bytes(uc.mem_read(DEST, 256)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--'+name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = FlashRead(a.stock), FlashRead(a.candidate)
    cases = itertools.chain(
        itertools.product((0, 1, 2, 5, 6, 7, 8, 15, 16, 17, 32, 64),
                          (0, 1, 5, 6, 7, 8, 10, 16, 32), (0, 2), (11, 0),
                          (0, 1), (0, 1000), ('ok',)),
        itertools.product((8, 17, 32), (7, 10), (2,), (11,), (0, 1),
                          (0, 100000), ('error', 'short', 'null', 'capacity')))
    count = failed = called = multi = 0
    examples = []
    for case in cases:
        for address, present in ((0x12345, True), (0, True), (0x12345, False)):
            args = (*case, address, present)
            x, y = stock.run_case(*args), candidate.run_case(*args)
            count += 1
            called += bool(x[1])
            multi += len(x[1]) > 1
            if x != y:
                failed += 1
                if len(examples) < 4:
                    examples.append(dict(case=args, stock_return=x[0], candidate_return=y[0],
                                         stock_events=x[1], candidate_events=y[1],
                                         output_equal=x[2] == y[2]))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-failed, match=not failed,
                          callback_cases=called, multi_chunk_cases=multi, examples=examples,
                          device_access=False, scope='Bounded simulated transport and response failures'),
                     indent=2))
    if failed or not called or not multi:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
