#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare TouchComm v1 message processing with a simulated SPI transport."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from unicorn import UC_HOOK_CODE
from unicorn import arm64_const as arm
from test_zte_tpd_gestures import Touch, TEXT, DEVICE, STACK, STUB, STOP

TASK = 0xb00000
BUFFER, REPORT, RESPONSE, PLATFORM, OUTPUT, ALLOCATION = (
    TASK + offset for offset in (0x4000, 0x8000, 0xa000, 0xc000, 0xe000, 0x10000))
READ, CALLBACK = STUB + 0x800, STUB + 0x900
SERVICES = dict.fromkeys(('__fortify_panic', '_printk', 'complete', 'completion_done', 'devm_kfree',
                         'devm_kmalloc', 'memcpy', 'memset', 'mutex_lock',
                         'mutex_unlock', 'usleep_range_state'), 0)


class Message(Touch):
    functions = ('syna_tcm_v1_read_message',)
    services = SERVICES
    extra_data = ('syna_tcm_v1_read', 'syna_request_managed_device',
                  'syna_tcm_v1_parse_idinfo')

    def __init__(self, path):
        super().__init__(path)
        self.uc.mem_map(TASK, 0x30000)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, TASK)
        self.uc.mem_write(TASK + 0x710, struct.pack('<Q', 0x12345678))
        for address, prefix in ((READ, 0x28a4201f), (CALLBACK, 0x9f93c40a)):
            self.uc.mem_write(address - 4, struct.pack('<II', prefix, 0xd65f03c0))
        # The stock ELF contains two local copies of the unlock helper.
        from elftools.elf.elffile import ELFFile
        with path.open('rb') as stream:
            symbols = ELFFile(stream).get_section_by_name('.symtab')
            unlocks = [TEXT + sym['st_value']
                       for sym in symbols.get_symbol_by_name('syna_tcm_buf_unlock')]
        for address in unlocks:
            self.uc.hook_add(UC_HOOK_CODE, self.direct, begin=address, end=address,
                             user_data='syna_tcm_buf_unlock')
        for name, address in self.symbols.items():
            self.uc.hook_add(UC_HOOK_CODE, self.direct, begin=address, end=address, user_data=name)

    def bus(self, buffer, length):
        self.calls.append(('read', length))
        if self.index == self.fail_at:
            return -5
        if self.index == 0:
            frame = bytes((0xa5, self.code, len(self.payload) & 255, len(self.payload) >> 8))
        else:
            frame = bytes((0xa5, 0 if self.index == self.discard_clear_at else 3))
        frame += self.payload
        self.index += 1
        self.uc.mem_write(buffer, (frame + bytes((0x5a,)) * length)[:length])
        return 0

    def direct(self, uc, pc, size, name):
        x, y, n = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
        result = 0
        if name == 'syna_tcm_v1_read':
            if not x or not y or not n:
                result = -241
            else:
                capacity = uc.reg_read(arm.UC_ARM64_REG_X3)
                result = -242 if capacity < y else self.bus(n, y)
        elif name == 'syna_tcm_buf_unlock':
            count = uc.mem_read(x + 64, 1)[0]
            uc.mem_write(x + 64, bytes(((count - 1) & 255,)))
        elif name == 'syna_request_managed_device':
            result = TASK if self.managed else 0
        elif name == 'syna_tcm_v1_parse_idinfo':
            self.calls.append(('idinfo', n))
        else:
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def service(self, uc, pc, size, context):
        x, y, n = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
        result = 0
        if pc == READ:
            result = self.bus(y, n)
        elif pc == CALLBACK:
            self.calls.append(('callback', x & 255, bytes(uc.mem_read(y, n)).hex() if n else '',
                               uc.reg_read(arm.UC_ARM64_REG_X3)))
        else:
            name = self.stubs[pc]
            if name == 'memcpy':
                if n:
                    uc.mem_write(x, bytes(uc.mem_read(y, n)))
                result = x
            elif name == 'memset':
                if n:
                    uc.mem_write(x, bytes((y & 255,)) * n)
                result = x
            elif name == 'devm_kmalloc':
                self.calls.append(('alloc', y))
                self.alloc_calls += 1
                result = 0 if self.alloc_fail or self.alloc_calls == self.fail_alloc_at else ALLOCATION + self.allocated
                self.allocated += (y + 15) & ~15
            elif name == 'devm_kfree':
                self.calls.append(('free', y))
            elif name == '__fortify_panic':
                raise ValueError('Fortify rejected a buffer access')
            elif name == 'complete':
                self.calls.append(('complete',))
            elif name == 'usleep_range_state':
                self.sleep_count += 1
            elif name not in ('_printk', 'mutex_lock', 'mutex_unlock', 'devm_kfree',
                              'completion_done'):
                raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run(self, code, payload, fail_at, callback, predict, crc, allocate=False,
            managed=True, alloc_fail=False, chunk_enabled=0, unit=0, limit=0,
            discard_clear_at=None, max_read=0, fail_alloc_at=0):
        uc = self.uc
        self.code, self.payload, self.fail_at = code, payload, fail_at
        self.managed, self.alloc_fail = managed, alloc_fail
        self.discard_clear_at, self.sleep_count = discard_clear_at, 0
        self.fail_alloc_at, self.alloc_calls = fail_alloc_at, 0
        self.index, self.allocated, self.calls = 0, 0, []
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(TASK + 0x4000, bytes(0x20000))
        for offset, value in ((0x48, PLATFORM), (0x240, BUFFER), (0x100, REPORT),
                              (0x148, RESPONSE), (0x1c0, OUTPUT)):
            uc.mem_write(DEVICE + offset, struct.pack('<Q', value))
        for offset in (0x248, 0x108, 0x150, 0x1c8):
            size = (0 if allocate else 0x2000) if offset == 0x248 else 0x1000
            uc.mem_write(DEVICE + offset, struct.pack('<I', size))
        uc.mem_write(DEVICE + 0x3c, struct.pack('<I', max_read))
        uc.mem_write(PLATFORM + 0x15, bytes([chunk_enabled]))
        uc.mem_write(PLATFORM + 0x18, struct.pack('<II', unit, limit))
        uc.mem_write(PLATFORM + 0x20, struct.pack('<Q', READ))
        if predict:
            uc.mem_write(DEVICE + 890, bytes((1,)))
            uc.mem_write(DEVICE + 892, struct.pack('<I', 4))
        if crc:
            uc.mem_write(DEVICE + 896, bytes((1,)))
        if callback:
            for base in (0x3d8, 0x13d8):
                uc.mem_write(DEVICE + base + 16 * code, struct.pack('<QQ', TASK, CALLBACK))
        for reg, value in ((arm.UC_ARM64_REG_X0, DEVICE), (arm.UC_ARM64_REG_X1, OUTPUT),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn['syna_tcm_v1_read_message'][0], STOP, count=200000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Read message did not return')
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls, self.sleep_count,
                *(bytes(uc.mem_read(address, length)).hex()
                  for address, length in ((OUTPUT, 1), (DEVICE + 0x1f4, 20), (BUFFER, 40),
                                          (REPORT, 32), (RESPONSE, 32), (ALLOCATION, 40))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        parser.add_argument('--' + name, required=True, type=Path)
    args = parser.parse_args()
    stock, candidate = Message(args.stock), Message(args.candidate)
    cases = list(itertools.product((0, 1, 2, 3, 0x10, 0x11, 0x12, 0x1f, 0x20, 0x80),
                                   (b'', b'abc', bytes(range(12))), (-1, 0, 1),
                                   (False, True), (False, True), (False, True)))
    cases += [(code, b'abc', fail, False, predict, crc, True, managed, alloc_fail)
              for code in (0, 0x10, 0x20) for fail in (-1, 0)
              for predict in (False, True) for crc in (False, True)
              for managed, alloc_fail in ((True, False), (False, False), (True, True))]
    cases += [(code, bytes(range(12)), -1, False, True, crc, False, True, False, 1, unit, limit)
              for code in (0, 0x10, 0x20) for crc in (False, True)
              for unit, limit in ((4, 8), (4, 16), (8, 16), (4, 4))]
    cases += [(3, b'abc', fail, False, False, False, False, True, False, 0, 0, 0, clear, size)
              for fail in (-1, 1, 2) for clear in (1, 3, None) for size in (0, 32)]
    cases += [(code, bytes(range(12)), -1, False, False, crc, True, True, False,
               0, 0, 0, None, 0, failure)
              for code in (0, 0x10, 0x20, 0x80) for crc in (False, True) for failure in (2, 3)]
    failures, count = [], 0
    for case in cases:
        count += 1
        old, new = stock.run(*case), candidate.run(*case)
        if old != new:
            failures.append(dict(case=[case[0], case[1].hex(), *case[2:]],
                                 differing_fields=[i for i, (a, b) in enumerate(zip(old, new)) if a != b]))
    guards = [candidate.run(0, b'', -1, False, False, False,
                            False, True, False, 1, 0, 0)[0] == 0xffffff0f]
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          match=not failures, passed=count-len(failures), case_count=count,
                          failures=failures[:12], invalid_chunk_guards_passed=sum(guards),
                          invalid_chunk_guard_cases=len(guards), device_access=False,
                          scope='Mocked headers, continuation, callbacks, prediction, CRC and read failures'), indent=2))
    if failures or not all(guards):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
