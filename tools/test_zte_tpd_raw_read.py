#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the raw-read ioctl in stock and rebuilt ARM64 modules."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from unicorn import arm64_const as arm
from test_zte_tpd_gestures import Touch, TEXT, BSS, STACK, STUB, STOP

TASK = 0xb00000
HANDLE, TCM, HW, BUFFER, ALLOC, USER, DEVICE = (
    TASK + offset for offset in (0x1000, 0x2000, 0x5000, 0x6000,
                                 0x7000, 0x8000, 0x9000))
READ = STUB + 0x800


class RawRead(Touch):
    functions = ('syna_cdev_ioctl_raw_read',)
    callback_offset = 0x20
    extra_data = ('g_cdev_data',)
    services = dict.fromkeys((
        '_printk', 'mutex_lock', 'mutex_unlock', 'syna_request_managed_device',
        'devm_kfree', 'devm_kmalloc', 'memset', '__check_object_size',
        '_check_object_size', '__arch_copy_to_user', '_copy_to_user',
        '__copy_to_user', '__stack_chk_fail'), 0)

    def __init__(self, path, stock):
        super().__init__(path)
        uc = self.uc
        uc.mem_map(TASK, 0x10000)
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, TASK)
        uc.mem_write(TASK + 0x710, struct.pack('<Q', 0x12345678))
        with path.open('rb') as stream:
            elf = ELFFile(stream)
            sym = elf.get_section_by_name('.symtab')
            self.bss_size = elf.get_section_by_name('.bss')['sh_size']
            if stock:
                self.buffer_state = self.symbols['g_cdev_data'] + 8
            else:
                def global_address(name):
                    value, = sym.get_symbol_by_name(name)
                    if elf.get_section(value['st_shndx']).name != '.bss':
                        raise ValueError('Unexpected caller buffer section')
                    return BSS + value['st_value']
                self.buffer_state = global_address('qword_31658')
                self.buffer_size = global_address('qword_31660')
                self.buffer_lock = global_address('qword_31668')
                self.buffer_depth = global_address('qword_31698')
            if stock:
                self.buffer_size = self.buffer_state + 8
                self.buffer_lock = self.buffer_state + 0x10
                self.buffer_depth = self.buffer_state + 0x40
        uc.mem_write(READ - 4, struct.pack('<II', 0x28a4201f, 0xd65f03c0))
        uc.hook_add(UC_HOOK_CODE, self.read, begin=READ, end=READ)
        start, size = self.fn[self.functions[0]]
        for pc in range(start, start + size, 4):
            word, = struct.unpack('<I', uc.mem_read(pc, 4))
            if ((word & 0xfff00000) in (0xd5300000, 0xd5100000)
                    and (word & 0xffffffe0) != 0xd5384100):
                uc.hook_add(UC_HOOK_CODE, self.system, begin=pc, end=pc,
                            user_data=word)

    def system(self, uc, pc, size, word):
        # Model privileged uaccess register operations without changing MMU state.
        if (word & 0xfff00000) == 0xd5300000 and (word & 31) != 31:
            uc.reg_write(getattr(arm, 'UC_ARM64_REG_X' + str(word & 31)), 0)
        uc.reg_write(arm.UC_ARM64_REG_PC, pc + 4)

    def read(self, uc, pc, size, context):
        x, y, n = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
        self.calls.append(('read', x, y, n & 0xffffffff))
        if self.read_result >= 0:
            uc.mem_write(y, bytes((i ^ 0x5a) & 255 for i in range(n)))
        uc.reg_write(arm.UC_ARM64_REG_X0, self.read_result & 0xffffffff)

    def service(self, uc, pc, size, context):
        if pc == READ:
            return
        name = self.stubs[pc]
        x, y, n = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
        result = 0
        if name in ('mutex_lock', 'mutex_unlock'):
            target = ('tcm' if x == TCM + 0x348 else
                      'buffer' if x == self.buffer_lock else hex(x))
            self.calls.append((name, target))
        elif name == 'syna_request_managed_device':
            available = self.device[min(self.device_calls, len(self.device) - 1)]
            self.device_calls += 1
            self.calls.append((name, available))
            result = DEVICE if available else 0
        elif name == 'devm_kfree':
            self.calls.append((name, x, y))
        elif name == 'devm_kmalloc':
            self.calls.append((name, x, y, n))
            result = 0 if self.alloc_fail else ALLOC
        elif name == 'memset':
            if n:
                uc.mem_write(x, bytes((y & 255,)) * n)
            result = x
        elif name in ('__arch_copy_to_user', '_copy_to_user', '__copy_to_user'):
            self.calls.append(('copy', x, y, n))
            if self.copy_fail:
                result = n
            elif n:
                uc.mem_write(x, bytes(uc.mem_read(y, n)))
        elif name not in ('_printk', '__check_object_size', '_check_object_size'):
            raise ValueError('Unexpected service: ' + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run(self, capacity, length, limit, transport, callback, read_result,
            device, alloc_fail, copy_fail, depth):
        uc = self.uc
        self.calls = []
        self.read_result, self.device = read_result, device
        self.device_calls = 0
        self.alloc_fail, self.copy_fail = alloc_fail, copy_fail
        uc.mem_write(BSS, bytes(self.bss_size))
        uc.mem_write(TASK + 0x1000, bytes(0x9000))
        uc.mem_write(HANDLE, struct.pack('<Q', TCM))
        uc.mem_write(TCM + 0x48, struct.pack('<Q', HW if transport else 0))
        uc.mem_write(HW + self.callback_offset, struct.pack('<Q', READ if callback else 0))
        uc.mem_write(self.buffer_state, struct.pack('<Q', BUFFER if capacity else 0))
        uc.mem_write(self.buffer_size, struct.pack('<II', capacity, 7))
        uc.mem_write(self.buffer_depth, bytes((depth,)))
        uc.mem_write(BUFFER, bytes([0xa5]) * 32)
        uc.mem_write(ALLOC, bytes([0xa5]) * 32)
        uc.mem_write(USER, bytes([0xa5]) * 32)
        for i, value in enumerate((HANDLE, USER, limit, length)):
            uc.reg_write(arm.UC_ARM64_REG_X0 + i, value)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
        uc.emu_start(self.fn[self.functions[0]][0], STOP, count=5000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Raw read did not return')
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls,
                (bytes(uc.mem_read(self.buffer_state, 8)) +
                 bytes(uc.mem_read(self.buffer_size, 8))).hex(),
                bytes(uc.mem_read(self.buffer_depth, 1)).hex(),
                *(bytes(uc.mem_read(addr, 32)).hex() for addr in (BUFFER, ALLOC, USER)))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        ap.add_argument('--' + name, type=Path, required=True)
    args = ap.parse_args()
    old, new = RawRead(args.stock, True), RawRead(args.candidate, False)
    failures, count = [], 0
    for case in itertools.product((0, 4, 16), (0, 1, 4, 8), (0, 4, 16),
                                  (False, True), (False, True), (0, -5),
                                  ((False, False), (False, True), (True, False), (True, True)),
                                  (False, True), (False, True), (0, 1)):
        # Compare symbolic buffer identity across the different BSS layouts.
        a, b = old.run(*case), new.run(*case)
        count += 1
        if a != b:
            failures.append(dict(case=case, stock=a, candidate=b))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          match=not failures, passed=count-len(failures), case_count=count,
                          failures=failures[:5], device_access=False,
                          scope='Raw read, allocation, callback, user copy and lock cleanup with mocked services'), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
