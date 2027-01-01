#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare touch event dispatch after a simulated TouchComm parse."""
import argparse
import collections
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_INTR
from unicorn import arm64_const as arm
from test_zte_tpd_gestures import Touch, STACK, STOP, DEVICE, TEXT, BSS, DATA, STRINGS

BIG_PAYLOAD, BIG_FRAME = 0x3000000, 0x3040000
CTX = 0xb00000
DEV, INPUT, PAYLOAD, FRAME, PDEV = (CTX+n for n in (0x2000, 0x3000, 0x4000, 0x5000, 0x6000))


class TouchEvents(Touch):
    extra_sections = (('.rodata', 0x1000000),)
    functions = ('syna_dev_process_touch_report',)
    extra_data = ('ufp_tp_ops', 'large_area_ignore_count', 'large_area_uevent_count')
    services = dict.fromkeys(('syna_tcm_parse_touch_report', 'input_event',
        'input_mt_report_slot_state', 'tpd_touch_press', 'tpd_touch_release',
        'one_key_report', 'report_ufp_uevent', 'ufp_report_gesture_uevent',
        'mutex_lock', 'mutex_unlock', '__wake_up', '__stack_chk_fail',
        'kobject_uevent_env', 'memcpy', '_printk'), 0)

    def __init__(self, path):
        super().__init__(path)
        # Clang may place the uevent environment array in .rodata. Apply its
        # pointer relocations to the same section bases used by the emulator.
        bases = {'.text': TEXT, '.bss': BSS, '.data': DATA,
                 '.rodata.str1.1': STRINGS, '.rodata': 0x1000000}
        with path.open('rb') as stream:
            elf = ELFFile(stream)
            for section in elf.iter_sections():
                if section['sh_type'] != 'SHT_RELA':
                    continue
                if elf.get_section(section['sh_info']).name != '.rodata':
                    continue
                symbols = elf.get_section(section['sh_link'])
                for rel in section.iter_relocations():
                    sym = symbols.get_symbol(rel['r_info_sym'])
                    idx = sym['st_shndx']
                    if not isinstance(idx, int):
                        continue
                    target = elf.get_section(idx).name
                    if target in bases and rel['r_info_type'] == 257:
                        value = bases[target] + sym['st_value'] + rel['r_addend']
                        self.uc.mem_write(bases['.rodata'] + rel['r_offset'], struct.pack('<Q', value))
        self.uc.mem_map(CTX, 0x10000)
        self.uc.mem_map(BIG_PAYLOAD, 0x40000)
        self.uc.mem_map(BIG_FRAME, 0x40000)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, CTX)
        self.uc.mem_write(CTX + 0x710, struct.pack('<Q', 0x12345678))
        self.uc.hook_add(UC_HOOK_INTR, self.interrupt)

    def interrupt(self, uc, number, ctx):
        raise ValueError(f'Unexpected interrupt {number} at {uc.reg_read(arm.UC_ARM64_REG_PC):x}')

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        a = [uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(6)]
        result = 0
        if name == '_printk':
            pass
        elif name == 'syna_tcm_parse_touch_report':
            self.calls.append((name, a[0] == DEV, a[1] in (PAYLOAD, BIG_PAYLOAD), a[2] & 0xffffffff, a[3] == CTX+16))
            result = self.parse
        elif name == 'memcpy':
            if a[2] > 0x40000:
                raise ValueError('Unexpected copy size')
            if a[2]:
                uc.mem_write(a[0], bytes(uc.mem_read(a[1], a[2])))
            self.calls.append((name, a[0] in (FRAME, BIG_FRAME),
                               a[1] in (PAYLOAD, BIG_PAYLOAD), a[2]))
            result = a[0]
        elif name == 'ufp_report_gesture_uevent':
            self.calls.append((name, bytes(uc.mem_read(a[0], 32)).split(b'\0')[0].decode()))
        elif name == 'kobject_uevent_env':
            env = struct.unpack('<Q', uc.mem_read(a[2], 8))[0]
            message = bytes(uc.mem_read(env, 32)).split(b'\0')[0].decode()
            self.calls.append((name, a[0]-PDEV, a[1], message))
        elif name in ('mutex_lock', 'mutex_unlock', '__wake_up'):
            self.calls.append((name, a[0]-CTX, *(v & 0xffffffff for v in a[1:4] if name == '__wake_up')))
        elif name in ('input_event', 'input_mt_report_slot_state', 'tpd_touch_press',
                      'tpd_touch_release', 'one_key_report', 'report_ufp_uevent'):
            nargs = dict(input_event=4, input_mt_report_slot_state=3, tpd_touch_press=6,
                         tpd_touch_release=2, one_key_report=4, report_ufp_uevent=1)[name]
            vals = a[:nargs]
            if name.startswith(('input_', 'tpd_')):
                vals = [vals[0] == INPUT, *(v & 0xffffffff for v in vals[1:])]
            else:
                vals = [v & 0xffffffff for v in vals]
            self.calls.append((name, *vals))
        else:
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def exercise(self, case, options=None):
        options = options or {}
        count, pattern, mode, one, gesture, self.parse, frame, large, ignore = case
        self.calls = []
        uc = self.uc
        uc.mem_write(CTX, bytes(0x10000))
        uc.mem_write(CTX+0x710, struct.pack('<Q', 0x12345678))
        uc.mem_write(DEVICE, bytes(8192))
        uc.mem_write(DEVICE+27, bytes((one,)))
        def put(address, fmt, *values):
            uc.mem_write(address, struct.pack(fmt, *values))
        put(CTX, '<Q', DEV)
        put(DEV+24, '<I', count)
        put(CTX+944, '<Q', INPUT if options.get('input', True) else 0)
        put(CTX+1404, '<I', mode)
        put(CTX+756, '<B', 1)
        put(CTX+544, '<I', gesture)
        put(CTX+1504, '<I', frame)
        big = 'big_length' in options
        put(CTX+1120, '<Q', BIG_FRAME if big else FRAME)
        if big:
            uc.mem_write(BIG_PAYLOAD, bytes(range(256)) * 1024)
            uc.mem_write(BIG_FRAME, bytes(0x40000))
        put(CTX+1508, '<I', large)
        put(CTX+1560, '<I', options.get('boot', 4 if pattern == 3 else 0))
        put(CTX+0x384, '<i', options.get('block', 0))
        put(CTX+0x584, '<B', options.get('override', 0))
        put(CTX+0x264, '<10B', *([options.get('previous', 0)] * 10))
        put(self.symbols['ufp_tp_ops'], '<Q', PDEV if large else 0)
        put(self.symbols['large_area_ignore_count'], '<i', ignore)
        put(self.symbols['large_area_uevent_count'], '<i', options.get('uevents', 0))
        uc.mem_write(PAYLOAD, bytes(range(64)))
        for i in range(count):
            status = 0 if pattern == 0 else 1 if pattern == 1 else (6 if i % 2 == 0 else 0) if pattern == 2 else 2
            put(CTX+24+i*52, '<B', status)
            width = options.get('width', 30)
            put(CTX+28+i*52, '<IIII', 100+i, 200+i, width+i, width+10+i)
        for reg, value in ((arm.UC_ARM64_REG_X0, options.get('code', 17)), (arm.UC_ARM64_REG_X1, BIG_PAYLOAD if big else PAYLOAD),
                           (arm.UC_ARM64_REG_X2, options.get('big_length', 64)), (arm.UC_ARM64_REG_X3, CTX if options.get('context', True) else 0),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK+0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn[self.functions[0]][0], STOP, count=40000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Touch report did not return')
        frame_state = (hashlib.sha256(bytes(uc.mem_read(BIG_FRAME, 0x40000))).hexdigest()
                       if big else bytes(uc.mem_read(FRAME, 64)).hex())
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                frame_state, bytes(uc.mem_read(CTX + 0x438, 4)).hex(),
                bytes(uc.mem_read(CTX + 0x468, 4)).hex(),
                *(bytes(uc.mem_read(a, n)).hex() for a, n in (
                    (CTX+612, 10), (self.symbols['large_area_ignore_count'], 4),
                    (self.symbols['large_area_uevent_count'], 4))))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--'+name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = TouchEvents(a.stock), TouchEvents(a.candidate)
    count, failed, examples, coverage = 0, 0, [], collections.Counter()
    for case in itertools.product((0, 1, 3, 10), (0, 1, 2, 3), (0, 2), (0, 1),
                                  (0, 1, 16, 128, 129), (0, -5), (0, 1), (0, 1), (-1, 0)):
        x, y = stock.exercise(case), candidate.exercise(case)
        count += 1
        coverage.update(c[0] for c in x[1])
        if x != y:
            failed += 1
            if len(examples) < 3:
                examples.append(dict(case=case, stock=x[:2], candidate=y[:2], state_matches=x[2:] == y[2:]))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-failed, match=failed == 0,
                          observed_services=dict(coverage), examples=examples, device_access=False,
                          scope='Input events and frame notifications with simulated parsing and kernel services'),
                     indent=2))
    if failed or not all(coverage[k] for k in ('__wake_up', 'input_event', 'tpd_touch_press', 'kobject_uevent_env')):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
