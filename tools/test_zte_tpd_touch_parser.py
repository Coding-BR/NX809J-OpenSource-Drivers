#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare selected TouchComm report fields with synthetic formats and payloads."""
import argparse
import collections
import hashlib
import itertools
import json
from pathlib import Path
import struct

from unicorn import UC_HOOK_INTR
from unicorn import arm64_const as arm
from test_zte_tpd_gestures import Touch, STACK, STOP

MEM = 0xb00000
DEV, CONFIG, DATA, OUTPUT = (MEM+n for n in (0x1000, 0x3000, 0x4000, 0x5000))


class TouchParser(Touch):
    functions = ('syna_tcm_parse_touch_report',)
    services = dict.fromkeys(('_printk', 'memset', '__stack_chk_fail'), 0)
    extra_data = ('default_custom_touch_format',)
    extra_sections = (('.rodata', 0xc00000),)

    def __init__(self, path):
        super().__init__(path)
        self.uc.mem_map(MEM, 0x10000)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, MEM)
        self.uc.hook_add(UC_HOOK_INTR, self.interrupt)

    def interrupt(self, uc, number, ctx):
        raise ValueError(f'Unexpected interrupt {number}')

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, n = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(3))
        if name == 'memset':
            if n > 0x1000:
                raise ValueError('Unexpected clear size')
            uc.mem_write(x, bytes((y & 255,))*n)
            result = x
        elif name == '_printk':
            result = 0
        else:
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result)

    def exercise(self, case):
        fmt, data, length, objects, mode, offset, present, *loop_start = case
        uc = self.uc
        uc.mem_write(MEM, bytes(0x10000))
        uc.mem_write(MEM+0x710, struct.pack('<Q', 0x12345678))
        def put(address, format_, *values):
            uc.mem_write(address, struct.pack(format_, *values))
        put(DEV+24, '<I', objects)
        put(DEV+400, '<Q', CONFIG)
        put(DEV+412, '<I', len(fmt))
        if loop_start:
            put(DEV+472, '<I', loop_start[0])
        elif fmt[0] == 1:
            put(DEV+472, '<I', 1)
        put(DEV+484, '<I', offset)
        put(DEV+908, '<I', mode)
        uc.mem_write(CONFIG, fmt)
        uc.mem_write(DATA, data)
        uc.mem_write(OUTPUT, b'\xa5'*0x220)
        for reg, value in ((arm.UC_ARM64_REG_X0, DEV if present else 0),
                           (arm.UC_ARM64_REG_X1, DATA), (arm.UC_ARM64_REG_X2, length),
                           (arm.UC_ARM64_REG_X3, OUTPUT), (arm.UC_ARM64_REG_X30, STOP),
                           (arm.UC_ARM64_REG_SP, STACK+0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn[self.functions[0]][0], STOP, count=10000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError(f'Parser did not return for format {fmt.hex()}')
        return uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, bytes(uc.mem_read(OUTPUT, 0x220))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--'+name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = TouchParser(a.stock), TouchParser(a.candidate)
    # Loop and custom callback opcodes require a full controller configuration.
    formats = [bytes((0,))] + [bytes((op, width, 0))
        for op in (*range(5, 24), 25, 26, 28, 29, 30) for width in (1, 4, 8, 12, 16, 32)]
    formats += [bytes((5, 3, 6, 5, 7, 8, 0)), bytes((5, 8, 6, 8, 7, 8, 8, 8, 0))]
    count, failed, examples, results, written = 0, 0, [], collections.Counter(), 0
    def field_cases():
        for fmt, pattern, length, objects, mode, offset, present in itertools.product(
                formats, (0, 1, 2), (0, 1, 2, 4, 8), (0, 1, 3), (0, 1), (0, 3), (True, False)):
            data = (bytes(64), bytes(range(64)), b'\xff'*64)[pattern]
            yield fmt, data, length, objects, mode, offset, present
    def loop_cases():
        for width, objects, offset, pattern in itertools.product((1, 4, 8, 12, 16, 32), (1, 2, 5, 10), (0, 3), (0, 1, 2)):
            fmt = bytes((1, 6, 4, 7, 4, 8, width, 3, 0))
            bits, pos = 0, offset
            for i in range(objects):
                bits |= i << pos
                pos += 4
                bits |= pattern << pos
                pos += 4
                bits |= ((i*123 + pattern*31) & ((1 << width)-1)) << pos
                pos += width
            data = bits.to_bytes((pos+7)//8+2, 'little')
            yield fmt, data, len(data), objects, 0, offset, True
    for case in itertools.chain(field_cases(), loop_cases()):
        fmt, data, length, objects, mode, offset, present, *loop_start = case
        x, y = stock.exercise(case), candidate.exercise(case)
        count += 1
        results[str(x[0])] += 1
        written += x[1][8:] != b'\xa5'*(0x220-8)
        if x != y:
            failed += 1
            if len(examples) < 3:
                examples.append(dict(format=fmt.hex(), data=data.hex(), length=length,
                                     objects=objects, mode=mode, offset=offset, present=present,
                                     stock_result=x[0], candidate_result=y[0], output_equal=x[1] == y[1]))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-failed, match=not failed,
                          stock_results=dict(results), output_written_cases=written,
                          examples=examples, device_access=False,
                          scope='Synthetic fields and bounded object loops, excluding custom callbacks'),
                     indent=2))
    if failed or not written:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
