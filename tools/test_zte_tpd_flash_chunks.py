#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare flash reads across chunks, transport failures and buffer limits."""
import argparse
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_cfi_callbacks import (
    RegisteredCallbacks, TCM, CONTEXT, SOURCE, OUTPUT, CALLBACK, TYPE_IDS,
)
from test_zte_tpd_touch_parser import MEM, STACK, STOP, arm


class FlashReader(RegisteredCallbacks):
    def callback(self, uc, pc, size, ctx):
        args = [uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(6)]
        if args[0] != TCM:
            raise ValueError('Unexpected flash context')
        command = bytes(uc.mem_read(args[2], 6))
        self.events.append((args[1], command.hex(), args[3], args[4], args[5]))
        index = len(self.events)
        length = command[4] * 2 + command[5] * 512
        result = -22 if index == self.fail_at else 0
        if not result:
            uc.mem_write(TCM + 340, struct.pack('<I', length + (index == self.bad_size)))
            uc.mem_write(TCM + 328, struct.pack('<Q', SOURCE))
            uc.mem_write(TCM + 336, struct.pack('<I', self.capacity))
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffff)

    def read(self, protocol, limit, length, delay, fail_at, bad_size, capacity):
        uc = self.uc
        uc.mem_write(MEM, bytes(0x10000))
        def put(address, format_, value):
            uc.mem_write(address, struct.pack(format_, value))
        put(MEM + 0x710, '<Q', 0x12345678)
        put(CALLBACK - 4, '<I', TYPE_IDS['syna_tcm_read_flash'])
        put(CALLBACK, '<I', 0xd65f03c0)
        put(TCM + 8, '<B', protocol)
        put(TCM + 9, '<B', 11)
        put(TCM + 60, '<I', limit)
        put(TCM + 72, '<Q', CONTEXT)
        put(CONTEXT + 20, '<B', 1)
        put(TCM + 920, '<Q', CALLBACK)
        uc.mem_write(SOURCE, bytes(range(256)) * 2)
        uc.mem_write(OUTPUT, b'\xa5' * 512)
        self.events, self.trap = [], None
        self.fail_at, self.bad_size, self.capacity = fail_at, bad_size, capacity
        for i, value in enumerate((TCM, 0x100, OUTPUT, length, delay)):
            uc.reg_write(arm.UC_ARM64_REG_X0 + i, value)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
        uc.emu_start(self.fn['syna_tcm_read_flash'][0], STOP, count=30000)
        if self.trap or uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Flash read did not return')
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff,
                tuple(self.events), bytes(uc.mem_read(OUTPUT, 256)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = FlashReader(a.stock), FlashReader(a.candidate)
    count = failures = 0
    coverage, examples = Counter(), []
    even = itertools.product(
        (1, 2), (8, 10, 16, 32, 70, 256), (2, 8, 16, 32, 64, 128),
        (0, 1, 1000, 4000), (0, 1, 2), (0, 1, 2), (0, 16, 256))
    odd = itertools.product(
        (1, 2), (9, 11, 17, 31, 71), (1, 3, 7, 9, 15, 17, 63, 65, 129),
        (0, 1, 1000, 4000), (0, 1, 2), (0, 1, 2), (0, 16, 256))
    for case in itertools.chain(even, odd):
        x, y = stock.read(*case), candidate.read(*case)
        count += 1
        coverage['multi_chunk'] += len(x[1]) > 1
        coverage['successful_copy'] += x[0] == 0 and x[2] != b'\xa5' * 256
        coverage['error_return'] += x[0] != 0
        if x != y:
            failures += 1
            if len(examples) < 5:
                examples.append(dict(case=case, stock_result=x[0], candidate_result=y[0],
                                     commands_equal=x[1] == y[1], output_equal=x[2] == y[2]))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-failures, match=not failures,
                          coverage=dict(coverage), examples=examples, device_access=False,
                          scope='Synthetic flash transport and buffer responses'), indent=2))
    if failures or not all(coverage.values()):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
