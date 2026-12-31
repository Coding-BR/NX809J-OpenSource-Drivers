#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare selected TouchComm v1 write paths using mocked ARM64 transports."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn import arm64_const as arm
from test_zte_tpd_gestures import Touch, TEXT, DEVICE, STACK, STUB, STOP

TASK, BUFFER, PAYLOAD, RESPONSE = 0xb00000, 0xb04000, 0xb08000, 0xb0c000
PLATFORM = DEVICE + 0x1000
ALLOC = TASK + 0x1000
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
        from elftools.elf.elffile import ELFFile
        with path.open('rb') as stream:
            symbols = ELFFile(stream).get_section_by_name('.symtab')
            read, = symbols.get_symbol_by_name('syna_tcm_v1_read_message')
            address = TEXT + read['st_value']
        self.uc.hook_add(UC_HOOK_CODE, self.read_message, begin=address, end=address)
        self.uc.mem_map(TASK, 0x10000)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, TASK)
        self.uc.mem_write(TASK + 0x710, struct.pack('<Q', 0x12345678))
        for address, prefix in ((WRITE, 0x28a4201f), (IRQ, 0x342e61b1), (WAIT, 0x0f989a7b)):
            self.uc.mem_write(address - 4, struct.pack('<II', prefix, 0xd65f03c0))

    def read_message(self, uc, pc, size, context):
        self.calls.append(('read_message',))
        uc.mem_write(DEVICE + 504, struct.pack('<I', self.read_status))
        uc.reg_write(arm.UC_ARM64_REG_X0, self.read_result & 0xffffffffffffffff)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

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
            if name == 'syna_request_managed_device':
                result = TASK if self.managed else 0
            elif name == 'devm_kmalloc':
                self.calls.append(('alloc', y))
                result = 0 if self.alloc_fail else ALLOC
                if result:
                    uc.mem_write(ALLOC, bytes(y))
            elif name == 'devm_kfree':
                self.calls.append(('free', y))
            elif name == 'syna_tcm_v1_read_message':
                self.calls.append(('read_message',))
                uc.mem_write(DEVICE + 504, struct.pack('<I', self.read_status))
                result = self.read_result
            elif name == '__stack_chk_fail':
                raise ValueError(name)
            elif name == 'memcpy':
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

    def run(self, length, limit, crc, irq, delay, status, write_result, has_write=True,
            capacity=0x2000, allocate=False, managed=True, alloc_fail=False, has_payload=True,
            flags=0, unit=0, chunk_limit=0, has_wait=True, read_status=0, read_result=0):
        uc = self.uc
        self.calls.clear()
        self.status, self.write_result = status, write_result
        self.managed, self.alloc_fail = managed, alloc_fail
        self.read_status, self.read_result = read_status, read_result
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(BUFFER, bytes(0x2000))
        uc.mem_write(PAYLOAD, bytes((i * 17 + 3) & 255 for i in range(512)))
        uc.mem_write(RESPONSE, bytes(1))
        uc.mem_write(DEVICE + 0x48, struct.pack('<Q', PLATFORM))
        uc.mem_write(DEVICE + 0x38, struct.pack('<I', limit))
        uc.mem_write(DEVICE + 0x208, struct.pack('<I', 100))
        uc.mem_write(DEVICE + 0x288, struct.pack('<QI', 0 if allocate else BUFFER, capacity))
        uc.mem_write(DEVICE + 0x380, bytes([crc]))
        uc.mem_write(PLATFORM + 0x28, struct.pack('<Q', WRITE if has_write else 0))
        uc.mem_write(PLATFORM + 0x14, struct.pack('<Bx2xII', 0, unit, chunk_limit))
        uc.mem_write(PLATFORM + 0x15, bytes([flags]))
        uc.mem_write(PLATFORM + 0x30, struct.pack('<QQ', WAIT if has_wait else 0, IRQ if irq else 0))
        for reg, value in ((arm.UC_ARM64_REG_X0, DEVICE), (arm.UC_ARM64_REG_X1, 0x42),
                           (arm.UC_ARM64_REG_X2, PAYLOAD if has_payload else 0), (arm.UC_ARM64_REG_X3, length),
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
    # A successful fragmented CRC write with this allocation exceeds the
    # declared capacity in stock. It is tested separately below.
    cases += [(n, limit, crc, irq, delay, status, result, present,
               0, True, managed, fail)
              for n in (0, 4, 12)
              for limit in (0, 8)
              for crc in (0, 1)
              for irq, delay, status, result, present in (
                  (False, 1, 0, 0, True), (True, 1, 0, -5, True))
              for managed, fail in ((True, False), (False, False), (True, True))
              if not (n == 12 and limit == 8 and crc and result == 0 and managed and not fail)]
    cases += [(n, limit, crc, False, delay, 1, 0, True,
               0x2000, False, True, False, True, 1, 4, boundary, wait, 0, read_result)
              for n in (4, 12, 32) for limit in (8, 16) for crc in (0, 1)
              for boundary in (4, 8, 16) for wait in (False, True)
              for delay, read_result in ((25, 0), (0, -5))]
    failures = []
    for case in cases:
        try:
            a, b = old.run(*case), new.run(*case)
        except Exception as exc:
            raise RuntimeError(f"Emulation failed for {case}") from exc
        if a != b:
            failures.append(dict(case=case, stock=a, candidate=b))
    # The stock CRC offset can exceed the allocated buffer. Check the candidate
    # alone for these intentional safety differences, without executing a null
    # payload or an out-of-bounds stock write.
    # Execute stock only with a larger mapped backing area. Record stores
    # outside its declared capacity to substantiate the intentional difference.
    excess = []
    def record_excess(uc, access, address, size, value, context):
        if BUFFER + 8 <= address < BUFFER + 0x2000:
            excess.append((address - BUFFER, size))
    hook = old.uc.hook_add(UC_HOOK_MEM_WRITE, record_excess)
    old.run(12, 8, 1, False, 1, 0, 0, capacity=8)
    old.uc.hook_del(hook)
    guards = [
        bool(excess),
        new.run(12, 8, 1, False, 1, 0, 0, capacity=8)[0] == 0xffffffea,
        new.run(4, 0, 1, True, 1, 0, 0, has_payload=False)[0] == 0xffffffea,
        new.run(32, 16, 1, True, 1, 0, 0, capacity=16)[0] == 0xffffffea,
        new.run(32, 16, 1, True, 1, 0, 0, capacity=16)[1][-1][0] == 'irq',
    ]
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          match=not failures, passed=len(cases)-len(failures), case_count=len(cases),
                          failures=failures[:8], safety_guards_passed=sum(guards), safety_guard_cases=len(guards),
                          stock_excess_stores=excess, device_access=False,
                          scope='Mocked writes, CRC, IRQ, wait and error paths'), indent=2))
    if failures or not all(guards):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
