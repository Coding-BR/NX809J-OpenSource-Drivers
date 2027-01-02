#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare selected touchscreen ioctl paths with mocked user copies and callbacks."""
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
DATA, SYN, HW, TCM, USER, PARAM, CONFIG = (
    TASK + offset for offset in (0x2000, 0x3000, 0x4000, 0x6000, 0x8000, 0x8100, 0x9000))
IRQ, RESET, SETUP, CONNECT = (STUB + offset for offset in (0x800, 0x900, 0xa00, 0xb00))


class Ioctl(Touch):
    functions = ('syna_cdev_ioctls',)
    extra_data = ('g_cdev_data',)
    extra_sections = (('.rodata', 0xc00000),)

    def __init__(self, path):
        # Only unresolved calls in this function are replaced with service stubs.
        with path.open('rb') as stream:
            elf = ELFFile(stream)
            symbols = elf.get_section_by_name('.symtab')
            # The kernel may emit access_ok as a local function. Map it when
            # present so calls in the reconstructed ioctl have a target.
            if symbols.get_symbol_by_name('access_ok') and 'access_ok' not in self.functions:
                self.functions = (*self.functions, 'access_ok')
            function, = symbols.get_symbol_by_name(self.functions[0])
            self.bss_size = elf.get_section_by_name('.bss')['sh_size']
            names = set()
            for section in elf.iter_sections():
                if section['sh_type'] != 'SHT_RELA' or section['sh_info'] != elf.get_section_index('.text'):
                    continue
                for relocation in section.iter_relocations():
                    if function['st_value'] <= relocation['r_offset'] < function['st_value'] + function['st_size']:
                        symbol = symbols.get_symbol(relocation['r_info_sym'])
                        if symbol['st_shndx'] == 'SHN_UNDEF':
                            names.add(symbol.name)
        if len(names) * 4 >= 0x800:
            raise ValueError('Service stubs overlap callback stubs')
        self.services = dict.fromkeys(names, 0)
        super().__init__(path)
        if 'access_ok' in self.fn:
            address, _ = self.fn['access_ok']
            self.uc.hook_add(UC_HOOK_CODE, self.user_access_ok, begin=address, end=address)
        self.uc.mem_map(TASK, 0x10000)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, TASK)
        self.uc.mem_write(TASK + 0x710, struct.pack('<Q', 0x12345678))
        for address, prefix in ((IRQ, 0x342e61b1), (RESET, 0x2b3cba1b), (SETUP, 0x04a0b1dd), (CONNECT, 0xae20471c)):
            self.uc.mem_write(address - 4, struct.pack('<II', prefix, 0xd65f03c0))
        with path.open('rb') as stream:
            symbols = ELFFile(stream).get_section_by_name('.symtab')
            for name in ('uaccess_ttbr0_enable', 'uaccess_ttbr0_disable', 'syna_request_managed_device', 'syna_tcm_reset'):
                for symbol in symbols.get_symbol_by_name(name) or []:
                    address = TEXT + symbol['st_value']
                    self.uc.hook_add(UC_HOOK_CODE, self.helper, begin=address, end=address, user_data=name)
        # Stock user access uses privileged registers. Model their effects without
        # changing the emulated kernel's memory translation state.
        start, size = self.fn[self.functions[0]]
        for pc in range(start, start + size, 4):
            word, = struct.unpack('<I', self.uc.mem_read(pc, 4))
            if (word & 0xfff00000) in (0xd5300000, 0xd5100000) and (word & 0xffffffe0) != 0xd5384100:
                self.uc.hook_add(UC_HOOK_CODE, self.system, begin=pc, end=pc, user_data=word)

    def user_access_ok(self, uc, pc, size, context):
        address = uc.reg_read(arm.UC_ARM64_REG_X0)
        length = uc.reg_read(arm.UC_ARM64_REG_X1)
        limit = 0x8000000000
        uc.reg_write(arm.UC_ARM64_REG_X0, int(length <= limit and address <= limit - length))
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def helper(self, uc, pc, size, name):
        if name == 'syna_request_managed_device':
            uc.reg_write(arm.UC_ARM64_REG_X0, TASK)
        if name == 'syna_tcm_reset':
            self.calls.append(('soft_reset', uc.reg_read(arm.UC_ARM64_REG_X0),
                               uc.reg_read(arm.UC_ARM64_REG_X1) & 0xffffffff))
            uc.reg_write(arm.UC_ARM64_REG_X0, 0)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def system(self, uc, pc, size, word):
        if (word & 0xfff00000) == 0xd5300000 and (word & 31) != 31:
            uc.reg_write(getattr(arm, 'UC_ARM64_REG_X' + str(word & 31)), 0)
        uc.reg_write(arm.UC_ARM64_REG_PC, pc + 4)

    def service(self, uc, pc, size, context):
        x, y, n = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
        result = 0
        if pc == IRQ:
            self.calls.append(('irq', x, y & 255))
            result = self.result
        elif pc == RESET:
            self.calls.append(('reset', x, bytes(uc.mem_read(x + 0xf8, 8)).hex()))
        elif pc == CONNECT:
            self.calls.append(('connect', x))
            result = self.result
        elif pc == SETUP:
            self.calls.append(('setup', x, y & 0xffffffff, n & 0xffffffff))
            result = self.result
        else:
            name = self.stubs[pc]
            if name == 'memset':
                if n:
                    uc.mem_write(x, bytes((y & 255,)) * n)
                result = x
            elif name == 'devm_kmalloc':
                result = CONFIG
            elif name in ('__arch_copy_from_user', 'raw_copy_from_user'):
                self.calls.append(('copy_from', n))
                if n:
                    uc.mem_write(x, bytes(uc.mem_read(y, n)))
            elif name in ('__arch_copy_to_user', 'raw_copy_to_user'):
                self.calls.append(('copy_to', n))
                if n:
                    uc.mem_write(x, bytes(uc.mem_read(y, n)))
            elif name not in ('_printk', 'mutex_lock', 'mutex_unlock', 'devm_kfree',
                              '__check_object_size', '_check_object_size'):
                raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run(self, opcode, argument, present, result, mode, limits, initial, firmware=0):
        uc = self.uc
        self.calls, self.result = [], result
        uc.mem_write(BSS, bytes(self.bss_size))
        uc.mem_write(DATA, bytes(0x8000))
        uc.mem_write(self.symbols['g_cdev_data'], struct.pack('<Q', DATA))
        uc.mem_write(DATA + 168, struct.pack('<Q', SYN))
        uc.mem_write(SYN, struct.pack('<Q', TCM))
        uc.mem_write(SYN + 0x270, struct.pack('<Q', HW))
        uc.mem_write(SYN + 0x582, bytes((1,)))
        uc.mem_write(SYN + 0x6b8, struct.pack('<Q', CONNECT))
        uc.mem_write(TCM + 9, bytes((firmware,)))
        uc.mem_write(HW + 0x40, struct.pack('<Q', IRQ if present else 0))
        uc.mem_write(HW + 0xbc, bytes((1,)))
        uc.mem_write(HW + 0xf8, struct.pack('<II', 25, 12))
        uc.mem_write(HW + 0x188, struct.pack('<Q', RESET if present else 0))
        uc.mem_write(TCM + 0x38, struct.pack('<II', *initial))
        uc.mem_write(TCM + 0x3a8, struct.pack('<Q', SETUP))
        uc.mem_write(USER, struct.pack('<IIQ', 5, 5, PARAM))
        uc.mem_write(PARAM, struct.pack('<BHH', mode, 42, 75))
        if opcode == 33:
            uc.mem_write(USER, struct.pack('<IIQ', 20, 20, PARAM))
            uc.mem_write(PARAM, struct.pack('<HHH', 0, *limits) + bytes(14))
        if opcode != 1:
            argument = USER
        for reg, value in ((arm.UC_ARM64_REG_X0, 0), (arm.UC_ARM64_REG_X1, opcode),
                           (arm.UC_ARM64_REG_X2, argument), (arm.UC_ARM64_REG_X30, STOP),
                           (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn[self.functions[0]][0], STOP, count=20000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Ioctl did not return')
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls,
                *(bytes(uc.mem_read(addr, size)).hex()
                  for addr, size in ((HW + 0xf8, 8), (TCM + 0x38, 16), (USER, 16), (PARAM, 20))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        parser.add_argument('--' + name, required=True, type=Path)
    args = parser.parse_args()
    stock, candidate = Ioctl(args.stock), Ioctl(args.candidate)
    cases = []
    for argument, present, result in itertools.product((0, 1, 2, 255), (False, True), (0, -5)):
        cases.append((1, argument, present, result, 1, (0, 0), (8, 16)))
    for present, mode in itertools.product((False, True), (0, 1)):
        cases.append((27, 0, present, 0, mode, (0, 0), (8, 16)))
    for limits, initial, result in itertools.product(
            ((0, 0), (8, 16), (32, 64), (32, 0), (0, 64)), ((8, 16), (32, 64)), (0, -5)):
        cases.append((33, 0, True, result, 1, limits, initial))
    for opcode, result in itertools.product((0, 27), (0, -5)):
        cases.append((opcode, 0, True, result, 0, (0, 0), (8, 16), 1))
    failures = []
    for case in cases:
        old, new = stock.run(*case), candidate.run(*case)
        if old != new:
            failures.append(dict(case=case, differing_fields=[i for i, (a, b) in enumerate(zip(old, new)) if a != b]))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          match=not failures, passed=len(cases)-len(failures), case_count=len(cases),
                          failures=failures[:8], device_access=False,
                          scope='Selected IRQ, hardware reset and transfer-limit ioctl paths'), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
