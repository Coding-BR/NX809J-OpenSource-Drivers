#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare firmware image metadata parsing against the stock ARM64 module."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct
import zlib

from elftools.elf.elffile import ELFFile
from test_zte_tpd_buffer_copy import BufferCopy, CODE, STR, ROD, MEM, STACK, STOP, arm

IMAGE, OUT = MEM+0x1000, MEM+0xa000
SYMBOL = 'syna_tcm_parse_fw_image'
NAMES = ('APP_CODE', 'APP_CODE_COPRO', 'APP_CONFIG', 'DISPLAY', 'BOOT_CODE',
         'BOOT_CONFIG', 'APP_PROD_TEST', 'F35_APP_CODE', 'FORCE', 'GAMMA',
         'TEMPERATURE_GAMM', 'LCM', 'LOOKUP', 'OEM', 'OPEN_SHORT', 'OTP',
         'PPDT', 'ROMBOOT_APP_CODE', 'TOOL_BOOT_CONFIG', 'JSON_CONFIG_AREA',
         'CUSTOM_CS_AREA', 'CUSTOM_LOCKDOWN_AREA', 'CUSTOM_MTP_AREA')


class Parser(BufferCopy):
    extra_stubs = ('memset', 'strnlen', 'strncmp', 'crc32_le', '__fortify_panic',
                   '__stack_chk_fail')

    def __init__(self, path):
        super().__init__(path, 0, SYMBOL)
        # The stock name tables contain ABS64 relocations in .rodata.
        with path.open('rb') as stream:
            elf = ELFFile(stream)
            syms = elf.get_section_by_name('.symtab')
            bases = {elf.get_section_index(n): a for n, a in
                     (('.text', CODE), ('.rodata', ROD), ('.rodata.str1.1', STR))}
            for sec in elf.iter_sections():
                if sec['sh_type'] != 'SHT_RELA' or sec['sh_info'] != elf.get_section_index('.rodata'):
                    continue
                for rel in sec.iter_relocations():
                    if rel['r_info_type'] != 257:
                        continue
                    sym = syms.get_symbol(rel['r_info_sym'])
                    if sym['st_shndx'] in bases:
                        value = bases[sym['st_shndx']] + sym['st_value'] + rel['r_addend']
                        self.uc.mem_write(ROD+rel['r_offset'], struct.pack('<Q', value))

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(3))
        read = lambda p, n: bytes(uc.mem_read(p, n))
        result = 0
        if name == 'memset':
            if z > 0x10000:
                raise ValueError('Unexpected memset size')
            uc.mem_write(x, bytes([y & 255])*z)
            result = x
        elif name == 'strnlen':
            result = read(x, y).find(b'\0')
            result = y if result < 0 else result
        elif name == 'strncmp':
            a, b = read(x, z).split(b'\0', 1)[0], read(y, z).split(b'\0', 1)[0]
            result = (a > b) - (a < b)
        elif name == 'crc32_le':
            result = zlib.crc32(read(y, z), (x & 0xffffffff) ^ 0xffffffff) ^ 0xffffffff
        elif name in ('__fortify_panic', '__stack_chk_fail'):
            raise ValueError(name)
        elif name != '_printk':
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run(self, image, size, present=True, output=True):
        uc = self.uc
        uc.mem_write(IMAGE, bytes(0x8000))
        uc.mem_write(IMAGE, image)
        uc.mem_write(OUT, bytes([0xa5])*0x310)
        for i, val in enumerate((IMAGE if present else 0, size, OUT if output else 0)):
            uc.reg_write(arm.UC_ARM64_REG_X0+i, val)
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK+0x1000)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK+0xfff0)
        uc.emu_start(self.start, STOP, count=100000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Parser did not return')
        return uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, bytes(uc.mem_read(OUT, 0x310))


def image(parts, magic=0x4818472b):
    buf = bytearray(0x100+len(parts)*0x100)
    struct.pack_into('<II', buf, 0, magic, len(parts))
    for i, (name, kind, valid) in enumerate(parts):
        off = 0x100+i*0x100
        struct.pack_into('<I', buf, 8+i*4, off)
        if kind == 'json':
            struct.pack_into('<II', buf, off, 0xc1fb41d8, 8)
            buf[off+8:off+16] = b'{"x":1} '
        elif kind == 'standard':
            struct.pack_into('<I', buf, off, 0x7c05e516)
            buf[off+4:off+4+len(name)] = name.encode()
            data = bytes((j+i) & 255 for j in range(16))
            crc = zlib.crc32(data) & 0xffffffff
            struct.pack_into('<III', buf, off+24, 0x123+i, len(data), crc if valid else crc ^ 1)
            buf[off+36:off+52] = data
        else:
            struct.pack_into('<I', buf, off, 0x12345678)
    return bytes(buf)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        parser.add_argument('--'+name, type=Path, required=True)
    args = parser.parse_args()
    old, new = Parser(args.stock), Parser(args.candidate)
    choices = [(name, 'standard', valid) for name in
               (*NAMES, 'UNKNOWN', ' ', 'APP_CODE_EXTRA') for valid in (False, True)]
    choices += [('', 'json', True), ('', 'other', True)]
    cases = itertools.chain(((),), ((x,) for x in choices), itertools.product(choices, repeat=2))
    count, failed, examples = 0, 0, []
    for parts in cases:
        buf = image(parts)
        x, y = old.run(buf, len(buf)), new.run(buf, len(buf))
        count += 1
        if x != y:
            failed += 1
            if len(examples) < 3:
                examples.append(list(parts))
    bad_offset = bytearray(image([('APP_CODE', 'standard', True)]))
    struct.pack_into('<I', bad_offset, 8, 0xffffffff)
    bad_length = bytearray(image([('APP_CODE', 'standard', True)]))
    struct.pack_into('<I', bad_length, 0x100+28, 0xffffffff)
    bad_count = bytearray(image([]))
    struct.pack_into('<I', bad_count, 4, 0xffffffff)
    guards = [(bytes(bad_offset), len(bad_offset), True, True),
              (bytes(bad_length), len(bad_length), True, True),
              (bytes(bad_count), len(bad_count), True, True),
              (image([]), 3, True, True), (image([]), 0, True, True),
              (image([]), 8, False, True), (image([]), 8, True, False)]
    guarded = sum(new.run(*case)[0] == 0xffffff0f for case in guards)
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-failed, match=not failed,
                          examples=examples, invalid_input_guard_cases=len(guards),
                          invalid_input_guards_passed=guarded, device_access=False,
                          scope='Synthetic partition metadata and CRC results, with bounded malformed-input guards'),
                     indent=2))
    if failed or guarded != len(guards):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
