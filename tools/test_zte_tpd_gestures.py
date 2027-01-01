#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare ARM64 touch sequences using the reported NX809J input ranges."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm

TEXT, BSS, DATA, STRINGS = 0x100000, 0x200000, 0x300000, 0x400000
STACK, STUB, DEVICE, INPUT, STOP, TICKS = (i << 20 for i in range(5, 11))
STRIDE = 0x88
SLOTS = 10
FUNCTIONS = ('tpd_touch_press', 'tpd_touch_release', 'tpd_touch_report',
             'point_report_reset', 'point_is_in_limit_area', 'ghost_check_area')
SERVICES = {'mutex_lock': 1, 'mutex_unlock': 1, 'input_event': 4,
            'input_mt_report_slot_state': 3, 'usleep_range_state': 3,
            'queue_delayed_work_on': 4, 'ufp_report_gesture_uevent': 1,
            'jiffies_to_msecs': 1, '_printk': 0}


class Touch:
    functions = FUNCTIONS
    services = SERVICES
    extra_data = ()
    extra_sections = ()
    external_data = {}
    stub_stride = 4

    def __init__(self, path):
        self.uc = uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        self.calls = []
        self.stubs = {}
        for addr, size in [(STACK, 0x4000), (STUB, 4096), (DEVICE, 8192), (TICKS, 4096)]:
            uc.mem_map(addr, size)
        with path.open('rb') as stream:
            elf = ELFFile(stream)
            if elf['e_machine'] != 'EM_AARCH64' or not elf.little_endian or elf['e_type'] != 'ET_REL':
                raise ValueError('Expected a little-endian AArch64 module')
            syms = elf.get_section_by_name('.symtab')
            bases = {}
            for name, addr in [('.text', TEXT), ('.bss', BSS), ('.data', DATA), ('.rodata.str1.1', STRINGS), *self.extra_sections]:
                section = elf.get_section_by_name(name)
                bases[elf.get_section_index(name)] = addr
                uc.mem_map(addr, (section['sh_size'] + 4095) & ~4095)
                if addr in (DATA, STRINGS) or (name, addr) in self.extra_sections:
                    uc.mem_write(addr, section.data())

            def symbol(name):
                sym, = syms.get_symbol_by_name(name)
                return bases[sym['st_shndx']] + sym['st_value'], sym['st_size']

            self.symbols = {name: symbol(name)[0] for name in self.extra_data}
            self.points, size = symbol('point_report_info')
            if size != STRIDE * SLOTS:
                raise ValueError('Unknown touch record layout')
            uc.mem_write(symbol('tpd_cdev')[0], struct.pack('<Q', DEVICE))
            self.fn = {name: symbol(name) for name in self.functions}
            text = elf.get_section_by_name('.text').data()
            for start, size in self.fn.values():
                uc.mem_write(start, text[start - TEXT:start - TEXT + size])
            for rs in elf.iter_sections():
                if rs['sh_type'] != 'SHT_RELA' or bases.get(rs['sh_info']) != TEXT:
                    continue
                for rel in rs.iter_relocations():
                    pc = TEXT + rel['r_offset']
                    if not any(start <= pc < start + size for start, size in self.fn.values()):
                        continue
                    sym = syms.get_symbol(rel['r_info_sym'])
                    kind = rel['r_info_type']
                    if sym.name == 'jiffies':
                        target = TICKS
                    elif sym.name in self.external_data:
                        target = self.external_data[sym.name] + rel['r_addend']
                    elif sym.name in self.services:
                        target = STUB + self.stub_stride * len(self.stubs)
                        self.stubs[target] = sym.name
                    else:
                        target = bases[sym['st_shndx']] + sym['st_value'] + rel['r_addend']
                    word, = struct.unpack('<I', uc.mem_read(pc, 4))
                    if kind in (282, 283):
                        word = (word & ~0x3ffffff) | (((target - pc) >> 2) & 0x3ffffff)
                    elif kind == 275:
                        delta = (target >> 12) - (pc >> 12)
                        word = (word & ~0x60ffffe0) | ((delta & 3) << 29) | (((delta >> 2) & 0x7ffff) << 5)
                    elif kind in (277, 278, 284, 285, 286):
                        shift = {277: 0, 278: 0, 284: 1, 285: 2, 286: 3}[kind]
                        if target % (1 << shift):
                            raise ValueError('Misaligned access')
                        word = (word & ~0x003ffc00) | (((target & 4095) >> shift) << 10)
                    else:
                        raise ValueError(f'Unsupported relocation {kind}')
                    uc.mem_write(pc, struct.pack('<I', word))
        uc.mem_write(STUB, struct.pack('<I', 0xd65f03c0) * (self.stub_stride // 4 * len(self.stubs)))
        uc.hook_add(UC_HOOK_CODE, self.service, begin=STUB, end=STUB + 4095)

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        args = [uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(SERVICES[name])]
        result = 0
        if name == 'jiffies_to_msecs':
            result = args[0] * 4 & 0xffffffff  # HZ=250
        elif name == 'queue_delayed_work_on':
            result = 1
        elif name == 'ufp_report_gesture_uevent':
            args[0] = bytes(uc.mem_read(args[0], 32)).split(b'\0')[0].decode()
        elif name.startswith('input_'):
            args[1:] = [arg & 0xffffffff for arg in args[1:]]
        if name != '_printk':
            self.calls.append((name, *args))
        uc.reg_write(arm.UC_ARM64_REG_X0, result)

    def run(self, rotation, edge, sequence):
        uc = self.uc
        memory = bytearray(4104)
        struct.pack_into('<I', memory, 16, rotation)
        struct.pack_into('<HH', memory, 1090, 12159, 26879)
        if edge:
            memory[37] = 1
            memory[39:43] = bytes([12] * 4)
            memory[52:56] = bytes([30] * 4)
            struct.pack_into('<H', memory, 60, 250)
            struct.pack_into('<Q', memory, 1208, 0xb00000)
        uc.mem_write(DEVICE, bytes(memory))
        uc.mem_write(self.points, bytes(STRIDE * SLOTS))
        history = []
        for step, args in enumerate(sequence):
            self.calls.clear()
            name = 'tpd_touch_release' if len(args) == 1 else 'tpd_touch_press'
            uc.mem_write(TICKS, struct.pack('<Q', 1000 + step * 4))
            for i, v in enumerate((INPUT, *args)):
                uc.reg_write(arm.UC_ARM64_REG_X0 + i, v)
            uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
            uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
            uc.emu_start(self.fn[name][0], STOP, count=4000)
            if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
                raise ValueError(f'{name} did not return')
            history.append((self.calls.copy(), bytes(uc.mem_read(self.points, STRIDE * SLOTS)),
                            bytes(uc.mem_read(DEVICE, len(memory)))))
        return history


def scenarios():
    for slot in range(SLOTS):
        other = (slot + 1) % SLOTS
        for r in range(4):
            center = (6080, 13440, slot, 24, 0)
            yield 'drag', r, False, [center, (7020, 14400, slot, 30, 0), (slot,)]
            yield 'pair', r, False, [center, (123, 456, other, 7, 0), (slot,), (other,)]
            yield 'corners', r, False, [(0, 0, slot, 0, 0), (12159, 26879, slot, 255, 0), (slot,)]
            yield 'edge', r, True, [(18, 14222, slot, 10, 0), (slot,)]
            yield 'cross', r, True, [(1, 12400, slot, 15, 0), center, (slot,)]
            yield 'pressure', r, False, [(55, 63, slot, 17, 92), (slot,)]
            yield 'idle', r, False, [(slot,)]
    yield 'ten', 0, False, [(300 + s * 500, 880, s, 5, 0) for s in range(SLOTS)] + [(s,) for s in reversed(range(SLOTS))]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--stock', type=Path, required=True)
    ap.add_argument('--candidate', type=Path, required=True)
    args = ap.parse_args()
    old, new = Touch(args.stock), Touch(args.candidate)
    counts, failed, examples = {}, {}, {}
    for name, rotation, edge, seq in scenarios():
        counts[name] = counts.get(name, 0) + 1
        a, b = (t.run(rotation, edge, seq) for t in (old, new))
        for step, (x, y) in enumerate(zip(a, b)):
            if x != y:
                failed[name] = failed.get(name, 0) + 1
                examples.setdefault(name, dict(rotation=rotation, step=step, stock_calls=x[0], candidate_calls=y[0],
                    point_offsets=[i for i, (v, w) in enumerate(zip(x[1], y[1])) if v != w],
                    device_offsets=[i for i, (v, w) in enumerate(zip(x[2], y[2])) if v != w]))
                break
    count = sum(counts.values())
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-sum(failed.values()), match=not failed,
                          cases=counts, device_access=False, failed=failed, examples=examples), indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
