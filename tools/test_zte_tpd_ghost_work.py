#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare ghost reset work, callback dispatch and CFI handling in ARM64 emulation."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from unicorn import UC_HOOK_CODE, UC_HOOK_INTR
from unicorn import arm64_const as arm
from test_zte_tpd_gestures import Touch, DEVICE, INPUT, STACK, STOP

CALLBACK = INPUT + 0x100
TYPE_ID = 0x73fc0d79


class GhostWork(Touch):
    functions = ('tp_ghost_check_work',)
    services = dict.fromkeys(('tp_ghost_check', 'ghost_check_reset', '_printk'), 0)

    def __init__(self, path):
        super().__init__(path)
        self.uc.mem_map(INPUT, 4096)
        self.uc.hook_add(UC_HOOK_CODE, self.callback, begin=CALLBACK, end=CALLBACK)
        self.uc.hook_add(UC_HOOK_INTR, self.interrupt)

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        result = 0
        if name == 'tp_ghost_check':
            self.calls.append(('check',))
            result = self.detected
        elif name == 'ghost_check_reset':
            self.calls.append(('clear',))
        elif name != '_printk':
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result)

    def callback(self, uc, pc, size, ctx):
        if uc.reg_read(arm.UC_ARM64_REG_X0) != DEVICE:
            raise ValueError('Unexpected callback context')
        self.calls.append(('callback',))
        uc.mem_write(DEVICE + 0x4a8, struct.pack('<I', self.callback_count & 0xffffffff))

    def interrupt(self, uc, number, ctx):
        pc = uc.reg_read(arm.UC_ARM64_REG_PC)
        word, = struct.unpack('<I', uc.mem_read(pc, 4))
        immediate = (word >> 5) & 0xffff
        if number != 7 or word & 0xffe0001f != 0xd4200000 or immediate & 0xfc00 != 0x8000:
            raise ValueError('Unexpected interrupt')
        self.trapped = True
        uc.emu_stop()

    def run_case(self, count, detected, present, valid, callback_count):
        uc = self.uc
        self.calls.clear()
        self.trapped = False
        self.detected, self.callback_count = detected, callback_count
        memory = bytearray(8192)
        memory[0x488] = 1
        struct.pack_into('<I', memory, 0x4a8, count & 0xffffffff)
        struct.pack_into('<Q', memory, 0xff0, CALLBACK if present else 0)
        uc.mem_write(DEVICE, bytes(memory))
        uc.mem_write(CALLBACK - 4, struct.pack('<II', TYPE_ID if valid else TYPE_ID ^ 1, 0xd65f03c0))
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
        uc.emu_start(self.fn['tp_ghost_check_work'][0], STOP, count=4000)
        if not self.trapped and uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Work function did not return')
        return self.trapped, self.calls.copy(), bytes(uc.mem_read(DEVICE, len(memory)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = GhostWork(a.stock), GhostWork(a.candidate)
    count = passed = traps = callbacks = 0
    failures = []
    for case in itertools.product((-2147483648, -1, 0, 1, 2, 3, 4, 2147483647),
                                  (False, True), (False, True), (False, True),
                                  (-1, 0, 3, 2147483647)):
        x, y = stock.run_case(*case), candidate.run_case(*case)
        count += 1
        traps += x[0]
        callbacks += ('callback',) in x[1]
        if x == y:
            passed += 1
        elif len(failures) < 5:
            failures.append({'case': case, 'stock_trap': x[0], 'candidate_trap': y[0],
                             'stock_calls': x[1], 'candidate_calls': y[1],
                             'state_equal': x[2] == y[2]})
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=passed, match=count == passed,
                          cfi_traps=traps, callbacks=callbacks, examples=failures,
                          device_access=False,
                          scope='Synthetic reset count, callback and pending-work state.'), indent=2))
    return 0 if count == passed else 1


if __name__ == '__main__':
    raise SystemExit(main())
