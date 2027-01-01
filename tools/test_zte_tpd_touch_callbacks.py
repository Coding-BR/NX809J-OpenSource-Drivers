#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare touch parser callback dispatch and arm64 CFI traps in emulation."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from unicorn import UC_HOOK_CODE
from test_zte_tpd_touch_parser import (
    TouchParser, MEM, DEV, CONFIG, DATA, OUTPUT, STACK, STOP, arm,
)

CALLBACK = MEM + 0x8000
TYPE_ID = 0x5464818f


class CallbackParser(TouchParser):
    def __init__(self, path):
        super().__init__(path)
        self.uc.hook_add(UC_HOOK_CODE, self.callback, begin=CALLBACK, end=CALLBACK)

    def interrupt(self, uc, number, ctx):
        pc = uc.reg_read(arm.UC_ARM64_REG_PC)
        instruction, = struct.unpack('<I', uc.mem_read(pc, 4))
        if number != 7 or instruction & 0xffe0001f != 0xd4200000:
            raise ValueError(f'Unexpected interrupt {number} at {pc:x}')
        immediate = (instruction >> 5) & 0xffff
        if immediate & 0xfc00 != 0x8000:
            raise ValueError(f'Unexpected trap {immediate:x}')
        target = uc.reg_read(arm.UC_ARM64_REG_X0 + (immediate & 31))
        expected = uc.reg_read(arm.UC_ARM64_REG_X17) & 0xffffffff
        self.trap = (immediate, target == CALLBACK, expected)
        uc.emu_stop()

    def callback(self, uc, pc, size, ctx):
        args = [uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(7)]
        opcode, config, index_ptr, report, state, length, context = args
        raw, = struct.unpack('<Q', uc.mem_read(state, 8))
        index, bit = raw >> 32, raw & 0xffffffff
        if index_ptr != state + 4 or config != CONFIG or report != DATA:
            raise ValueError('Unexpected callback arguments')
        self.events.append((opcode, index, bit, length, context))
        skip, step, result = self.action
        if result >= 0:
            raw = (((index + skip) & 0xffffffff) << 32) | ((bit + step) & 0xffffffff)
            uc.mem_write(state, struct.pack('<Q', raw))
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffff)

    def run(self, fmt, kind, action, valid_type):
        uc = self.uc
        uc.mem_write(MEM, bytes(0x10000))
        uc.mem_write(MEM + 0x710, struct.pack('<Q', 0x12345678))
        signature = TYPE_ID if valid_type else TYPE_ID ^ 1
        uc.mem_write(CALLBACK - 4, struct.pack('<II', signature, 0xd65f03c0))

        def put(address, format_, value):
            uc.mem_write(address, struct.pack(format_, value))

        put(DEV + 24, '<I', 10)
        put(DEV + 400, '<Q', CONFIG)
        put(DEV + 412, '<I', len(fmt))
        put(DEV + 472, '<I', 1)
        if kind in ('custom', 'both'):
            put(DEV + 960, '<Q', CALLBACK)
            put(DEV + 952, '<Q', 0x9876)
        if kind in ('gesture', 'both'):
            put(DEV + 976, '<Q', CALLBACK)
            put(DEV + 968, '<Q', 0x1234)
        uc.mem_write(CONFIG, fmt)
        uc.mem_write(DATA, b'\xab\xcd\xef\x12')
        uc.mem_write(OUTPUT, b'\xa5' * 0x220)
        self.events, self.trap, self.action = [], None, action
        for reg, value in (
            (arm.UC_ARM64_REG_X0, DEV), (arm.UC_ARM64_REG_X1, DATA),
            (arm.UC_ARM64_REG_X2, 4), (arm.UC_ARM64_REG_X3, OUTPUT),
            (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0),
        ):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn[self.functions[0]][0], STOP, count=10000)
        if not self.trap and uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Parser did not return')
        result = None if self.trap else uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff
        return result, bytes(uc.mem_read(OUTPUT, 0x220)), tuple(self.events), self.trap


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = CallbackParser(args.stock), CallbackParser(args.candidate)
    count = failures = callbacks = traps = 0
    examples = []
    for op, kind, action, prefix, valid in itertools.product(
        (0x10, 0x1b, 0x1f, 0x20, 0x7f, 0xca, 0xff),
        ('none', 'custom', 'gesture', 'both'),
        ((0, 0, 0), (1, 3, 0), (2, 7, 0), (0, 0, -22), (1, 0, 1)),
        (b'', bytes((6, 4))), (False, True),
    ):
        fmt = prefix + bytes((op, 8, 6, 8, 0))
        x = stock.run(fmt, kind, action, valid)
        y = candidate.run(fmt, kind, action, valid)
        count += 1
        callbacks += bool(x[2])
        traps += bool(x[3])
        if x != y:
            failures += 1
            if len(examples) < 5:
                examples.append(dict(format=fmt.hex(), kind=kind, action=action,
                                     valid_type=valid, stock_result=x[0], candidate_result=y[0],
                                     stock_events=x[2], candidate_events=y[2],
                                     stock_trap=x[3], candidate_trap=y[3], output_equal=x[1] == y[1]))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-failures, match=not failures,
                          callback_cases=callbacks, cfi_trap_cases=traps, examples=examples,
                          device_access=False, scope='Synthetic callbacks and CFI traps'), indent=2))
    if failures or not callbacks or not traps:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
