#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare registered driver callbacks and CFI failure paths in ARM64 emulation."""
import argparse
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from test_zte_tpd_touch_callbacks import CallbackParser, CALLBACK, TYPE_ID
from test_zte_tpd_touch_parser import MEM, STACK, STOP, arm
from test_zte_tpd_gestures import DEVICE, TEXT, STUB

TCM, USER, CONTEXT, SOURCE, OUTPUT = (MEM + n for n in (0x2000, 0x4000, 0x5000, 0x6000, 0x7000))
SLOTS = {
    'suspend_tp_need_awake': 0xe68, 'tpd_resume_work': 0xe08,
    'tpd_suspend_work': 0xe10, 'suspend_store': 0xe60,
    'tp_pen_only_write': 0xf88, 'tp_sensibility_level_write': 0xf68,
    'syna_tcm_read_flash': 920,
    'set_gpio_mode': 0xf58, 'tpd_reset_gpio_output': 0xeb0,
}


TYPE_IDS = {
    'suspend_tp_need_awake': (-2139014615) & 0xffffffff,
    'tpd_resume_work': (-1066802076) & 0xffffffff,
    'tpd_suspend_work': (-1066802076) & 0xffffffff,
    'suspend_store': 953529488,
    'tp_pen_only_write': (-506053183) & 0xffffffff,
    'tp_sensibility_level_write': (-506053183) & 0xffffffff,
    'syna_tcm_read_flash': 606091918,
    'set_gpio_mode': (-506053183) & 0xffffffff,
    'tpd_reset_gpio_output': (-1560483463) & 0xffffffff,
}


class RegisteredCallbacks(CallbackParser):
    functions = tuple(SLOTS)
    services = dict.fromkeys(('_printk', '__stack_chk_fail', '__check_object_size',
                              '_inline_copy_from_user', 'kstrtouint', 'kstrtouint_from_user',
                              'mutex_lock', 'mutex_unlock', 'memcpy', 'memset',
                              '__arch_copy_from_user', '__fortify_panic'), 0)

    def __init__(self, path):
        super().__init__(path)
        # Stock can branch directly to its local user-copy helper without a relocation.
        with path.open('rb') as stream:
            elf = ELFFile(stream)
            symbols = elf.get_section_by_name('.symtab')
            helpers = [s for s in symbols.get_symbol_by_name('_inline_copy_from_user') or []
                       if isinstance(s['st_shndx'], int)]
            if helpers:
                target, stub = TEXT + helpers[0]['st_value'], STUB + 0xc00
                self.stubs[stub] = '_inline_copy_from_user'
                self.uc.mem_write(stub, struct.pack('<I', 0xd65f03c0))
                for start, length in self.fn.values():
                    for pc in range(start, start + length, 4):
                        word, = struct.unpack('<I', self.uc.mem_read(pc, 4))
                        if word & 0xfc000000 != 0x94000000:
                            continue
                        delta = word & 0x03ffffff
                        if delta & 0x02000000:
                            delta -= 0x04000000
                        if pc + 4 * delta == target:
                            self.uc.mem_write(pc, struct.pack('<I', 0x94000000 | (((stub-pc) >> 2) & 0x03ffffff)))

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z, w = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(4))
        result = 0
        if name in ('__stack_chk_fail', '__fortify_panic'):
            raise ValueError('Stack check failed')
        if name == 'memset':
            if z > 0x1000:
                raise ValueError('Unexpected clear size')
            uc.mem_write(x, bytes((y & 255,)) * z)
            result = x
        elif name in ('_inline_copy_from_user', '__arch_copy_from_user', 'memcpy'):
            if z > 0x100:
                raise ValueError('Unexpected copy size')
            uc.mem_write(x, bytes(uc.mem_read(y, z)))
            result = x if name == 'memcpy' else 0
        elif name in ('kstrtouint', 'kstrtouint_from_user'):
            result = -22 if self.invalid_input else 0
            if not result:
                uc.mem_write(w if name == 'kstrtouint_from_user' else z,
                             struct.pack('<I', self.value))
        elif name not in ('_printk', '__check_object_size', 'mutex_lock', 'mutex_unlock'):
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def callback(self, uc, pc, size, ctx):
        args = [uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(6)]
        if self.name == 'syna_tcm_read_flash':
            if args[0] != TCM:
                raise ValueError('Unexpected flash context')
            data = bytes(uc.mem_read(args[2], 6))
            self.events.append((args[1], data.hex(), args[3], args[4], args[5]))
            if self.result >= 0:
                length = data[4] * 2 + data[5] * 512
                uc.mem_write(TCM + 340, struct.pack('<I', length))
                uc.mem_write(TCM + 328, struct.pack('<Q', SOURCE))
                uc.mem_write(TCM + 336, struct.pack('<I', 256))
        elif self.name == 'tpd_reset_gpio_output':
            self.events.append(('gpio', args[0] & 255))
        elif self.name == 'suspend_tp_need_awake':
            self.events.append(('awake',))
        elif self.name in ('tpd_resume_work', 'tpd_suspend_work'):
            self.events.append(('pm', args[0]))
        else:
            self.events.append(('write', args[0], args[1]))
        uc.reg_write(arm.UC_ARM64_REG_X0, self.result & 0xffffffff)

    def run_case(self, name, present, valid, value, invalid_input, result):
        uc = self.uc
        uc.mem_write(MEM, bytes(0x10000))
        uc.mem_write(DEVICE, bytes(8192))
        uc.mem_write(MEM + 0x710, struct.pack('<Q', 0x12345678))
        uc.mem_write(CALLBACK - 4, struct.pack('<II', TYPE_IDS[name] if valid else TYPE_IDS[name] ^ 1, 0xd65f03c0))
        def put(address, fmt, val):
            uc.mem_write(address, struct.pack(fmt, val))
        self.name, self.value, self.invalid_input, self.result = name, value, invalid_input, result
        if name == 'syna_tcm_read_flash':
            put(TCM + 9, '<B', 11)
            put(TCM + 920, '<Q', CALLBACK)
        else:
            put(DEVICE + SLOTS[name], '<Q', CALLBACK if present else 0)
        put(DEVICE + 0xdd8, '<Q', CONTEXT)
        put(DEVICE + 1192, '<I', 1)
        uc.mem_write(USER, b'1\n\0')
        uc.mem_write(SOURCE, bytes(range(256)))
        self.events, self.trap = [], None
        args = ((TCM, 0x100, OUTPUT, 8, 1000) if name == 'syna_tcm_read_flash'
                else (0, USER, 2, 0) if name in ('suspend_store', 'tp_pen_only_write',
                                                  'tp_sensibility_level_write')
                else (1,) if name in ('set_gpio_mode', 'tpd_reset_gpio_output') else (0,))
        for i, arg in enumerate(args):
            uc.reg_write(arm.UC_ARM64_REG_X0 + i, arg)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
        uc.emu_start(self.fn[name][0], STOP, count=20000)
        if not self.trap and uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Callback caller did not return')
        void = name in ('tpd_resume_work', 'tpd_suspend_work', 'tpd_reset_gpio_output')
        returned = None if self.trap or void else uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff
        # Only compare fields these functions own, avoiding unrelated kernel object bytes.
        offsets = (22, 1089, 1192)
        state = tuple(bytes(uc.mem_read(DEVICE + off, 4)).hex() for off in offsets)
        return returned, tuple(self.events), self.trap, state, bytes(uc.mem_read(OUTPUT, 8)).hex()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = RegisteredCallbacks(a.stock), RegisteredCallbacks(a.candidate)
    count = failures = callbacks = traps = 0
    examples, callback_by_function, traps_by_function = [], Counter(), Counter()
    for name, present, valid, value, invalid, result in itertools.product(
        SLOTS, (False, True), (False, True), (0, 1), (False, True), (0, 1, -22)
    ):
        if name == 'syna_tcm_read_flash' and not present:
            continue  # The original requires a non-null transport callback.
        case = (name, present, valid, value, invalid, result)
        x, y = stock.run_case(*case), candidate.run_case(*case)
        count += 1
        callbacks += bool(x[1])
        traps += bool(x[2])
        if x[1]:
            callback_by_function[name] += 1
        if x[2]:
            traps_by_function[name] += 1
        if x != y:
            failures += 1
            if len(examples) < 5:
                examples.append(dict(case=case, stock=x, candidate=y))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-failures, match=not failures,
                          callback_cases=callbacks, cfi_trap_cases=traps,
                          callbacks_by_function=dict(callback_by_function),
                          traps_by_function=dict(traps_by_function), examples=examples,
                          device_access=False, scope='Registered callbacks with mocked kernel services'),
                     indent=2))
    if failures or set(callback_by_function) != set(SLOTS) or set(traps_by_function) != set(SLOTS):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
