#!/usr/bin/env python3
"""Compare selected stock and candidate zte_misc paths in local ARM64 emulation.

Requires unicorn and pyelftools. This is not a kernel or device test.
"""
import argparse
import json
import re
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm64_const import (UC_ARM64_REG_X0, UC_ARM64_REG_X1,
                                 UC_ARM64_REG_X2, UC_ARM64_REG_X3, UC_ARM64_REG_LR,
                                 UC_ARM64_REG_PC, UC_ARM64_REG_SP, UC_ARM64_REG_SP_EL0)

X0, X1, X2 = UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2
MASK = (1 << 64) - 1
SCRATCH, STACK, STUB = 0x6000000, 0x5000000, 0x4000000
STOP = STUB + 0xff000


def signed32(value):
    value &= 0xffffffff
    return value - (1 << 32) if value & (1 << 31) else value


class Machine:
    def __init__(self, path):
        self.uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        self.uc.mem_map(STUB, 0x100000)
        self.uc.mem_map(STACK, 0x10000)
        self.uc.mem_map(SCRATCH, 0x20000)
        self.uc.reg_write(UC_ARM64_REG_SP_EL0, SCRATCH + 0x10000)
        self.uc.mem_write(SCRATCH + 0x10710, struct.pack('<Q', 0x12345678))
        self.next_stub = STUB + 0x100
        self.external = {}
        self.hooks = {}
        self.events = []
        self.get_text = b'42\n'
        self.get_result = 3
        self.set_result = 0
        self.symbols = {}
        self.load_module(path, 0x1000000)
        self.uc.hook_add(UC_HOOK_CODE, self.on_code)

    def load_module(self, path, address):
        """Load another relocatable module into a separate address range."""
        sections = {}
        module_symbols = {}
        with open(path, 'rb') as stream:
            elf = ELFFile(stream)
            if elf['e_machine'] != 'EM_AARCH64' or elf['e_type'] != 'ET_REL':
                raise ValueError('Expected AArch64 relocatable ELF')
            for i, section in enumerate(elf.iter_sections()):
                if not section['sh_flags'] & 2 or not section['sh_size']:
                    continue
                size = (section['sh_size'] + 4095) & ~4095
                self.uc.mem_map(address, size)
                sections[i] = address
                if section['sh_type'] != 'SHT_NOBITS':
                    self.uc.mem_write(address, section.data())
                address += size
            symtab = elf.get_section_by_name('.symtab')
            symbols = list(symtab.iter_symbols())
            values = []
            for sym in symbols:
                idx = sym['st_shndx']
                if isinstance(idx, int) and idx in sections:
                    addr = sections[idx] + sym['st_value']
                elif idx == 'SHN_UNDEF' and sym.name:
                    addr = self.stub(sym.name)
                else:
                    addr = 0
                values.append(addr)
                if sym.name and addr:
                    module_symbols[sym.name] = addr
                    self.symbols.setdefault(sym.name, addr)
            for section in elf.iter_sections():
                if section['sh_type'] != 'SHT_RELA' or section['sh_info'] not in sections:
                    continue
                base = sections[section['sh_info']]
                for rel in section.iter_relocations():
                    p = base + rel['r_offset']
                    s = values[rel['r_info_sym']] + rel['r_addend']
                    self.relocate(rel['r_info_type'], p, s)
        return module_symbols

    def stub(self, name):
        if name not in self.external:
            addr = self.next_stub
            self.next_stub += 0x10
            self.external[name] = addr
            self.hooks[addr] = name
        return self.external[name]

    def relocate(self, kind, p, s):
        if kind == 257:  # ABS64
            self.uc.mem_write(p, struct.pack('<Q', s & MASK))
            return
        if kind == 260:  # PREL64
            self.uc.mem_write(p, struct.pack('<Q', (s - p) & MASK))
            return
        if kind == 261:  # PREL32
            self.uc.mem_write(p, struct.pack('<I', (s - p) & 0xffffffff))
            return
        ins = struct.unpack('<I', self.uc.mem_read(p, 4))[0]
        if kind in (282, 283):  # JUMP26, CALL26
            delta = s - p
            if delta % 4 or not -(1 << 27) <= delta < (1 << 27):
                raise ValueError('Branch out of range')
            ins = (ins & ~0x3ffffff) | ((delta >> 2) & 0x3ffffff)
        elif kind == 275:  # ADR_PREL_PG_HI21
            delta = ((s & ~4095) - (p & ~4095)) >> 12
            ins = (ins & ~0x60ffffe0) | ((delta & 3) << 29) | (((delta >> 2) & 0x7ffff) << 5)
        elif kind in (277, 278, 285, 286):  # ADD and LD/ST low 12 bits
            shift = {277: 0, 278: 0, 285: 2, 286: 3}[kind]
            ins = (ins & ~0x3ffc00) | (((s & 4095) >> shift) << 10)
        else:
            raise ValueError(f'Unsupported relocation {kind}')
        self.uc.mem_write(p, struct.pack('<I', ins))

    def string(self, addr):
        if not addr:
            raise ValueError('Null string')
        result = bytearray()
        for i in range(4096):
            ch = self.uc.mem_read(addr + i, 1)[0]
            if not ch:
                return bytes(result)
            result.append(ch)
        raise ValueError('Unterminated string')

    def on_code(self, uc, address, size, user):
        name = self.hooks.get(address)
        if name is None:
            return
        a, b, c = (uc.reg_read(reg) for reg in (X0, X1, X2))
        if name == 'strlen':
            result = len(self.string(a))
        elif name == 'strnlen':
            result = len(self.string(a)[:b])
        elif name in ('strcmp', 'strncmp'):
            left, right = self.string(a), self.string(b)
            if name == 'strncmp':
                left, right = left[:c], right[:c]
            result = (left > right) - (left < right)
        elif name == 'sscanf':
            fmt = self.string(b)
            value = self.string(a)
            if fmt == b'%d':
                m = re.match(rb'\s*([+-]?\d+)', value)
                if m:
                    uc.mem_write(c, struct.pack('<I', int(m[1]) & 0xffffffff))
                result = int(bool(m))
            elif fmt in (b'%s', b'%63s'):
                m = re.match(rb'\s*(\S{1,63})', value)
                if m:
                    uc.mem_write(c, m[1] + b'\0')
                result = int(bool(m))
            else:
                raise ValueError(f'Unsupported sscanf format {fmt!r}')
        elif name == 'snprintf':
            fmt = self.string(c)
            if fmt not in (b'%d', b'%d\n', b'%d\t', b'%d\x0a'):
                raise ValueError(f'Unsupported snprintf format {fmt!r}')
            value = fmt % signed32(uc.reg_read(UC_ARM64_REG_X3))
            if b:
                uc.mem_write(a, value[:b - 1] + b'\0')
            result = len(value)
        elif name in ('_printk', 'printk', '_dev_warn'):
            result = 0
        elif name == 'test_get':
            self.events.append(('get', b))
            uc.mem_write(a, self.get_text + b'\0')
            result = self.get_result
        elif name == 'test_set':
            self.events.append(('set', self.string(a).decode(), b))
            result = self.set_result
        else:
            raise ValueError(f'Unexpected call to {name}')
        uc.reg_write(X0, result & MASK)
        uc.reg_write(UC_ARM64_REG_PC, uc.reg_read(UC_ARM64_REG_LR))

    def put(self, offset, data):
        addr = SCRATCH + offset
        self.uc.mem_write(addr, data)
        return addr

    def call(self, name, *args):
        for reg, value in zip((X0, X1, X2), (*args, 0, 0, 0)):
            self.uc.reg_write(reg, value & MASK)
        self.uc.reg_write(UC_ARM64_REG_SP, STACK + 0xfff0)
        self.uc.reg_write(UC_ARM64_REG_LR, STOP)
        self.uc.emu_start(self.symbols[name], STOP, count=100000)
        if self.uc.reg_read(UC_ARM64_REG_PC) != STOP:
            raise RuntimeError(f'{name} did not return')
        return signed32(self.uc.reg_read(X0))


def exercise(path, case):
    m = Machine(path)
    name = m.put(0x100, b'policy_enable\0')
    unknown = m.put(0x200, b'unknown\0')
    value = m.put(0x300, b'7\0')
    param = m.put(0x400, struct.pack('<Q', name) + bytes(64))
    get, set_ = m.stub('test_get'), m.stub('test_set')
    for addr, sig in ((get, 0x2990b6e9), (set_, 0x4cf999cb)):
        m.uc.mem_write(addr - 4, struct.pack('<I', sig))
    descriptor = m.put(0x500, struct.pack('<QQQQQ', name, set_, get, 0, 0x1234))
    missing = m.put(0x600, struct.pack('<QQQQQ', unknown, 0, 0, 0, 0))
    nameless = m.put(0x800, struct.pack('<QQQQQ', 0, 0, 0, 0, 0))
    priv = 0x5678
    if case == 'fallback_private':
        priv = 0
    elif case == 'callback_error':
        m.get_result, m.set_result = -5, -5
    elif case == 'invalid_number':
        m.get_text, m.get_result = b'not-a-number', 12
    elif case == 'empty_callbacks':
        m.put(0x500, struct.pack('<QQQQQ', name, 0, 0, 0, 0))
    calls = []
    for func, args in [
        ('zte_misc_register_callback', (0, 0)),
        ('zte_misc_register_callback', (nameless, 0)),
        ('zte_misc_register_callback', (missing, 0)),
        ('zte_misc_get_node_val', (name,)),
        ('zte_misc_register_callback', (descriptor, priv)),
        ('zte_misc_register_callback', (descriptor, 0)),
        ('zte_misc_get_node_val', (name,)),
        ('zte_misc_get_node_val', (unknown,)),
        ('zte_misc_common_callback_get', (SCRATCH + 0x700, param)),
        ('zte_misc_common_callback_set', (value, param)),
    ]:
        calls.append([func, m.call(func, *args)])
    return {'calls': calls, 'events': m.events,
            'get_buffer': m.string(SCRATCH + 0x700).decode()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stock', required=True)
    parser.add_argument('--candidate', required=True)
    args = parser.parse_args()
    results = {}
    for case in ('normal', 'fallback_private', 'callback_error', 'invalid_number', 'empty_callbacks'):
        stock, candidate = exercise(args.stock, case), exercise(args.candidate, case)
        results[case] = {'match': stock == candidate, 'stock': stock, 'candidate': candidate}
    match = all(result['match'] for result in results.values())
    print(json.dumps({'match': match, 'cases': results}, indent=2))
    if not match:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
