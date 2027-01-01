#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare character-device registration and error unwinding with mocked services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from test_zte_tpd_cdev_open import Open, MEM, PLATFORM, STATE, BSS, TEXT, STACK, STOP, arm

CLASS, DEVICE = MEM + 0x8000, MEM + 0x7000
RODATA, MODULE = 0xc00000, 0xd00000


class Create(Open):
    functions = ('syna_cdev_create',)
    extra_sections = (('.rodata', RODATA), ('.gnu.linkonce.this_module', MODULE))
    services = dict.fromkeys(('_printk', '__mutex_init', '__init_waitqueue_head',
                              'alloc_chrdev_region', 'register_chrdev_region',
                              'unregister_chrdev_region', 'cdev_init', 'cdev_add',
                              'cdev_del', 'class_create', 'class_destroy', 'device_create'), 0)

    def __init__(self, path):
        super().__init__(path)
        with path.open('rb') as stream:
            symbols = ELFFile(stream).get_section_by_name('.symtab')
            major = (symbols.get_symbol_by_name('syna_cdev_major') or
                     symbols.get_symbol_by_name('syna_cdev_create.cdev_major_num'))
            self.major = BSS + major[0]['st_value']
            self.devnode = TEXT + symbols.get_symbol_by_name('syna_cdev_devnode')[0]['st_value']
            third = symbols.get_symbol_by_name('qword_31668')
            self.mutexes = (self.globals['qword_316A0'], self.globals['qword_316D0'],
                            BSS + third[0]['st_value'] if third else BSS + 0x7d8)

    def service(self, uc, pc, size, context):
        name = self.stubs[pc]
        x, y, z, w, v = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(5))
        result = 0
        if name == '__mutex_init':
            self.calls.append((name, self.mutexes.index(x)))
        elif name == '__init_waitqueue_head':
            self.calls.append((name, x-STATE))
        elif name == 'alloc_chrdev_region':
            self.calls.append((name, y, z))
            if self.fail == name:
                result = self.error
            else:
                uc.mem_write(x, struct.pack('<I', 240 << 20))
        elif name == 'register_chrdev_region':
            self.calls.append((name, x, y))
            result = self.error if self.fail == name else 0
        elif name == 'cdev_init':
            self.calls.append((name, x-STATE, bool(y)))
        elif name == 'cdev_add':
            self.calls.append((name, x-STATE, y, z))
            result = self.error if self.fail == name else 0
        elif name == 'cdev_del':
            self.calls.append((name, x-STATE))
        elif name == 'class_create':
            self.calls.append((name,))
            result = self.error if self.fail == name else CLASS
        elif name == 'class_destroy':
            self.calls.append((name, x == CLASS))
        elif name == 'device_create':
            self.calls.append((name, x == CLASS, y, z, w, bytes(uc.mem_read(v, 5)).hex()))
            result = self.error if self.fail == name else DEVICE
        elif name == 'unregister_chrdev_region':
            self.calls.append((name, x & 0xffffffff, y))
        elif name != '_printk':
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run(self, major, fail, error, missing=None):
        uc = self.uc
        self.fail, self.error, self.calls = fail, error, []
        uc.mem_write(MEM, bytes(0x10000))
        uc.mem_write(STATE+0x384, struct.pack('<I', 7))
        uc.mem_write(STATE+0x4f0, struct.pack('<I', 5))
        uc.mem_write(self.major, struct.pack('<I', major))
        uc.mem_write(self.symbols['g_cdev_data'], bytes(8))
        for name in ('qword_31700', 'qword_31708', 'qword_31710'):
            uc.mem_write(self.globals[name], struct.pack('<Q', 0x12345678))
        for reg, value in ((arm.UC_ARM64_REG_X0, 0 if missing == 'state' else STATE),
                           (arm.UC_ARM64_REG_X1, 0 if missing == 'platform' else PLATFORM),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK+0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn['syna_cdev_create'][0], STOP, count=30000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        cdev = bytes(uc.mem_read(STATE+0x2f8, 0x88))
        cls = bytes(uc.mem_read(CLASS, 0x100))
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                bytes(uc.mem_read(self.major, 4)), bytes(uc.mem_read(STATE+0x380, 24)),
                bytes(uc.mem_read(STATE+0x4f0, 24)),
                [bytes(uc.mem_read(self.globals[n], 8))
                 for n in ('qword_31700', 'qword_31708', 'qword_31710')],
                struct.pack('<Q', MODULE) in cdev, struct.pack('<Q', self.devnode) in cls,
                bytes(uc.mem_read(self.symbols['g_cdev_data'], 8)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        parser.add_argument('--'+name, type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = Create(args.stock), Create(args.candidate)
    failures, count = [], 0
    for case in itertools.product((0, 240), ('', 'alloc_chrdev_region', 'register_chrdev_region',
                                            'cdev_add', 'class_create', 'device_create'), (-5, -12, -22)):
        count += 1
        if stock.run(*case) != candidate.run(*case):
            failures.append(list(case))
    guards = [candidate.run(0, '', -12, missing)[0] == 0xffffffea
              for missing in ('state', 'platform')]
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          match=not failures, passed=count-len(failures), case_count=count,
                          failures=failures[:10], invalid_input_guards_passed=sum(guards),
                          invalid_input_guard_cases=len(guards), device_access=False,
                          scope='Registration, resource unwinding and error returns'), indent=2))
    if failures or not all(guards):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
