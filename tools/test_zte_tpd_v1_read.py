#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare TouchComm v1 read validation and transport calls on ARM64."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from unicorn import arm64_const as arm
from test_zte_tpd_gestures import Touch, DEVICE, STACK, STUB, STOP

TRANSPORT = DEVICE + 0x1000
BUFFER = STACK + 0x1000
CALLBACK = STUB + 0x800
KCFI = 0x28a4201f


class Read(Touch):
    functions = ('syna_tcm_v1_read',)
    services = {'_printk': 0}

    def __init__(self, path):
        super().__init__(path)
        # The indirect call checks the same type prefix as syna_spi_read.
        self.uc.mem_write(CALLBACK - 4, struct.pack('<II', KCFI, 0xd65f03c0))

    def callback(self, uc, pc, size, context):
        p, data, length = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
        self.calls.append((p, data, length))
        if self.result >= 0:
            uc.mem_write(data, bytes([self.marker]))
        uc.reg_write(arm.UC_ARM64_REG_X0, self.result & 0xffffffff)

    def service(self, uc, pc, size, context):
        if pc == CALLBACK:
            return self.callback(uc, pc, size, context)
        if self.stubs[pc] != '_printk':
            raise ValueError(self.stubs[pc])
        uc.reg_write(arm.UC_ARM64_REG_X0, 0)

    def run(self, length, capacity, limit, transport, callback, result, marker, null_data):
        self.calls.clear()
        self.result, self.marker = result, marker
        self.uc.mem_write(DEVICE, bytes(0x1100))
        self.uc.mem_write(BUFFER, bytes(64))
        self.uc.mem_write(DEVICE + 0x3c, struct.pack('<I', limit))
        self.uc.mem_write(DEVICE + 0x48, struct.pack('<Q', TRANSPORT if transport else 0))
        self.uc.mem_write(TRANSPORT + 0x20, struct.pack('<Q', CALLBACK if callback else 0))
        for reg, value in ((arm.UC_ARM64_REG_X0, DEVICE), (arm.UC_ARM64_REG_X1, length),
                           (arm.UC_ARM64_REG_X2, 0 if null_data else BUFFER),
                           (arm.UC_ARM64_REG_X3, capacity), (arm.UC_ARM64_REG_X30, STOP),
                           (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            self.uc.reg_write(reg, value)
        self.uc.emu_start(self.fn['syna_tcm_v1_read'][0], STOP, count=1000)
        if self.uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Read did not return')
        return (self.uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff,
                self.calls.copy(), self.uc.mem_read(BUFFER, 1)[0])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        parser.add_argument('--' + name, required=True, type=Path)
    args = parser.parse_args()
    stock, candidate = Read(args.stock), Read(args.candidate)
    cases = [
        (0, 0, 0, True, True, 0, 0xa5, True),
        (0, 0, 0, False, False, 0, 0xa5, False),
        (4, 3, 0, True, True, 4, 0xa5, False),
        (4, 4, 3, True, True, 4, 0xa5, False),
        (4, 4, 4, False, True, 4, 0xa5, False),
        (4, 4, 4, True, False, 4, 0xa5, False),
        (4, 4, 4, True, True, -5, 0xa5, False),
        (4, 4, 4, True, True, 0, 0xa5, False),
        (4, 4, 4, True, True, 4, 0xa5, False),
        (4, 4, 0, True, True, 4, 0x00, False),
        (4, 4, 0, True, True, 4, 0x5a, False),
    ]
    failures = []
    for case in cases:
        old, new = stock.run(*case), candidate.run(*case)
        if old != new:
            failures.append(dict(case=case, stock=old, candidate=new))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          match=not failures, passed=len(cases)-len(failures), case_count=len(cases),
                          failures=failures, device_access=False,
                          scope='Mock transport callback, length limits, errors and marker'), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
