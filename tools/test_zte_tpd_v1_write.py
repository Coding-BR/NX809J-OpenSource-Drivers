#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare selected TouchComm v1 write paths using mocked ARM64 transports."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from unicorn import arm64_const as arm
from test_zte_tpd_gestures import Touch, DEVICE, STACK, STUB, STOP

TASK, BUFFER, PAYLOAD, RESPONSE = 0xb00000, 0xb04000, 0xb08000, 0xb0c000
PLATFORM = DEVICE + 0x1000
WRITE, IRQ, WAIT = (STUB + offset for offset in (0x800, 0x900, 0xa00))
SERVICES = dict.fromkeys(('_printk', '__stack_chk_fail', '__msecs_to_jiffies',
                         'devm_kfree', 'devm_kmalloc', 'memcpy', 'memset', 'msleep',
                         'mutex_lock', 'mutex_unlock', 'syna_request_managed_device',
                         'syna_tcm_v1_read_message', 'usleep_range_state',
                         'wait_for_completion_timeout'), 0)


class Write(Touch):
    functions = ('syna_tcm_v1_write_message',)
    services = SERVICES
    extra_sections = (('.rodata', 0xc00000),)

    def __init__(self, path):
        super().__init__(path)
        self.uc.mem_map(TASK, 0x10000)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, TASK)
        self.uc.mem_write(TASK + 0x710, struct.pack('<Q', 0x12345678))
        for address, prefix in ((WRITE, 0x28a4201f), (IRQ, 0x342e61b1), (WAIT, 0x0f989a7b)):
            self.uc.mem_write(address - 4, struct.pack('<II', prefix, 0xd65f03c0))

    def service(self, uc, pc, size, context):
        x, y, n = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
        result = 0
        if pc == WRITE:
            self.calls.append(('write', x, bytes(uc.mem_read(y, n)).hex()))
            result = self.write_result
        elif pc == IRQ:
            self.calls.append(('irq', x, y & 255))
            result = 1
        elif pc == WAIT:
            self.calls.append(('wait', x, y & 0xffffffff))
            uc.mem_write(DEVICE + 504, struct.pack('<I', self.status))
        else:
            name = self.stubs[pc]
            if name == '__stack_chk_fail':
                raise ValueError(name)
            if name == 'memcpy':
                if n:
                    uc.mem_write(x, bytes(uc.mem_read(y, n)))
                result = x
            elif name == 'memset':
                if n:
                    uc.mem_write(x, bytes([y & 255]) * n)
                result = x
            elif name in ('msleep', 'wait_for_completion_timeout'):
                self.calls.append((name, x if name == 'msleep' else 0))
                uc.mem_write(DEVICE + 504, struct.pack('<I', self.status))
            elif name == '__msecs_to_jiffies':
                result = (x + 3) // 4
            elif name == 'usleep_range_state':
                self.calls.append((name, x, y, n))
            elif name not in ('_printk', 'mutex_lock', 'mutex_unlock'):
                raise ValueError(f'Unexpected service {name}')
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run(self, length, limit, crc, irq, delay, status, write_result, has_write=True):
        uc = self.uc
        self.calls.clear()
        self.status, self.write_result = status, write_result
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(BUFFER, bytes(0x2000))
        uc.mem_write(PAYLOAD, bytes((i * 17 + 3) & 255 for i in range(512)))
        uc.mem_write(RESPONSE, bytes(1))
        uc.mem_write(DEVICE + 0x48, struct.pack('<Q', PLATFORM))
        uc.mem_write(DEVICE + 0x38, struct.pack('<I', limit))
        uc.mem_write(DEVICE + 0x208, struct.pack('<I', 100))
        uc.mem_write(DEVICE + 0x288, struct.pack('<QI', BUFFER, 0x2000))
        uc.mem_write(DEVICE + 0x380, bytes([crc]))
        uc.mem_write(PLATFORM + 0x28, struct.pack('<Q', WRITE if has_write else 0))
        uc.mem_write(PLATFORM + 0x30, struct.pack('<QQ', WAIT, IRQ))
        for reg, value in ((arm.UC_ARM64_REG_X0, DEVICE), (arm.UC_ARM64_REG_X1, 0x42),
                           (arm.UC_ARM64_REG_X2, PAYLOAD), (arm.UC_ARM64_REG_X3, length),
                           (arm.UC_ARM64_REG_X4, RESPONSE), (arm.UC_ARM64_REG_X5, delay),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn['syna_tcm_v1_write_message'][0], STOP, count=100000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Write did not return')
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                bytes(uc.mem_read(RESPONSE, 1)).hex(),
                bytes(uc.mem_read(DEVICE + 500, 16)).hex())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        parser.add_argument('--' + name, required=True, type=Path)
    args = parser.parse_args()
    old, new = Write(args.stock), Write(args.candidate)
    cases = [(n, limit, crc, irq, delay, status, result, present)
             for n in (0, 1, 4, 12, 32)
             for limit in (0, 8, 16)
             for crc in (0, 1)
             for irq, delay, status, result, present in (
                 (False, 1, 2, 0, True), (True, 1, 2, 0, True),
                 (False, 0, 2, 0, True), (True, 0, 0, 0, True),
                 (False, 1, 2, -5, True), (False, 1, 2, 0, False))]
    failures = []
    for case in cases:
        a, b = old.run(*case), new.run(*case)
        if a != b:
            failures.append(dict(case=case, stock=a, candidate=b))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          match=not failures, passed=len(cases)-len(failures), case_count=len(cases),
                          failures=failures[:8], device_access=False,
                          scope='Mocked writes, CRC, IRQ, wait and error paths'), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
