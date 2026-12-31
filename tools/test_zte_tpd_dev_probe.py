#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare touchscreen device initialization with mocked kernel services."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from unicorn import arm64_const as arm
from elftools.elf.elffile import ELFFile
from test_zte_tpd_gestures import Touch, STACK, STUB, STOP, DEVICE

TASK, PDEV, PDATA, CTX, TCM, FRAME, WQ, MANAGED = (
    0xb00000 + i * 0x10000 for i in range(8)
)
SERVICES = dict.fromkeys((
    '_printk', '__stack_chk_fail', '__init_swait_queue_head',
    '__init_waitqueue_head', '__mutex_init', 'syna_request_managed_device',
    'devm_kmalloc', 'syna_tcm_allocate_device', 'syna_tcm_config_timings',
    '__kmalloc_large_noprof', 'misc_register', 'device_set_wakeup_capable',
    'device_wakeup_enable', 'syna_dev_connect', 'syna_cdev_create',
    'syna_sysfs_create_dir', 'syna_ts_register_for_panel_events',
    'alloc_workqueue', 'zte_get_boot_mode', 'completion_done', 'complete',
    'syna_cdev_remove', 'syna_dev_disconnect', 'kfree', 'devm_kfree',
    'syna_tcm_remove_device',
), 0)


def put(uc, address, fmt, *values):
    uc.mem_write(address, struct.pack(fmt, *values))


def read64(uc, address):
    return struct.unpack('<Q', uc.mem_read(address, 8))[0]


def signed32(value):
    value &= 0xffffffff
    return value - 0x100000000 if value & 0x80000000 else value


def redirect_local_calls(model, path):
    # The stock linker resolved some local calls before the ELF was saved.
    # Redirect those calls to the same service stubs as relocatable calls.
    with path.open('rb') as stream:
        elf = ELFFile(stream)
        symbols = elf.get_section_by_name('.symtab')
        names = {0x100000 + s['st_value']: s.name for s in symbols.iter_symbols()
                 if s['st_info']['type'] == 'STT_FUNC'
                 and isinstance(s['st_shndx'], int)
                 and elf.get_section(s['st_shndx']).name == '.text'}
    for start, size in model.fn.values():
        for pc in range(start, start + size, 4):
            word, = struct.unpack('<I', model.uc.mem_read(pc, 4))
            if word >> 26 != 0b100101:
                continue
            delta = word & 0x3ffffff
            if delta & (1 << 25):
                delta -= 1 << 26
            target = pc + delta * 4
            if start <= target < start + size or target in model.stubs:
                continue
            name = names.get(target)
            if name not in model.services:
                raise ValueError(f'Unrecognized local call at {pc:#x}')
            stub = STUB + 4 * len(model.stubs)
            model.stubs[stub] = name
            put(model.uc, stub, '<I', 0xd65f03c0)
            put(model.uc, pc, '<I', (word & ~0x3ffffff) | (((stub - pc) >> 2) & 0x3ffffff))

class Probe(Touch):
    functions = ('syna_dev_probe',)
    services = SERVICES
    extra_sections = (('.rodata', 0x1000000), ('.codetag.alloc_tags', 0x2000000))

    def __init__(self, path):
        super().__init__(path)
        redirect_local_calls(self, path)
        self.uc.mem_map(TASK, 0x80000)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, TASK)
        put(self.uc, TASK + 0x710, '<Q', 0x12345678)

    def service(self, uc, pc, size, context):
        name = self.stubs[pc]
        a, b, c, d = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(4))
        result = 0
        if name == '__stack_chk_fail':
            raise ValueError('Stack check failed')
        if name == 'syna_request_managed_device':
            result = 0 if self.failure == 'managed' else MANAGED
        elif name == 'devm_kmalloc':
            self.calls.append((name, a, b))
            result = 0 if self.failure == 'device_alloc' else CTX
        elif name == 'syna_tcm_allocate_device':
            self.calls.append((name, b, c))
            if self.failure == 'tcm_alloc':
                result = -12
            elif self.failure != 'tcm_null':
                put(uc, a, '<Q', TCM)
        elif name == 'syna_tcm_config_timings':
            self.calls.append((name, a, c & 0xffffffff, d & 0xffffffff,
                               bytes(uc.mem_read(b, 40)).hex()))
            result = -5 if self.failure == name else 0
        elif name == '__kmalloc_large_noprof':
            self.calls.append((name, a))
            result = 0 if self.failure == 'frame_alloc' else FRAME
        elif name in ('misc_register', 'syna_dev_connect', 'syna_cdev_create',
                      'syna_sysfs_create_dir'):
            self.calls.append((name,))
            result = -5 if self.failure == name else 0
        elif name == 'alloc_workqueue':
            self.calls.append((name,))
            result = 0 if self.failure == 'workqueue' else WQ
        elif name == 'zte_get_boot_mode':
            result = 0
        elif name == 'completion_done':
            result = 0
        elif name in ('complete', 'syna_cdev_remove', 'syna_dev_disconnect',
                      'kfree', 'devm_kfree', 'syna_tcm_remove_device',
                      'device_set_wakeup_capable', 'device_wakeup_enable',
                      'syna_ts_register_for_panel_events'):
            self.calls.append((name, a if name in ('complete', 'kfree',
                               'devm_kfree', 'syna_tcm_remove_device') else None))
        elif name not in ('_printk', '__init_swait_queue_head',
                          '__init_waitqueue_head', '__mutex_init'):
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run(self, failure):
        uc = self.uc
        self.failure, self.calls = failure, []
        uc.mem_write(TASK + 0x10000, bytes(0x70000))
        if failure != 'no_platform_data':
            put(uc, PDEV + 160, '<Q', PDATA)
        for offset in (248, 344, 348, 352, 356, 360, 364, 368, 372, 376):
            put(uc, PDATA + offset, '<I', offset)
        for reg, value in ((arm.UC_ARM64_REG_X0, PDEV),
                           (arm.UC_ARM64_REG_X30, STOP),
                           (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn['syna_dev_probe'][0], STOP, count=50000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Probe did not return')
        return signed32(uc.reg_read(arm.UC_ARM64_REG_X0)), self.calls.copy()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        parser.add_argument('--' + name, required=True, type=Path)
    args = parser.parse_args()
    stock, candidate = Probe(args.stock), Probe(args.candidate)
    cases = (None, 'no_platform_data', 'managed', 'device_alloc', 'tcm_alloc',
             'tcm_null', 'syna_tcm_config_timings', 'misc_register',
             'syna_dev_connect', 'syna_cdev_create', 'syna_sysfs_create_dir')
    results = []
    for case in cases:
        old, new = stock.run(case), candidate.run(case)
        results.append(dict(case=case or 'success', match=old == new,
                            stock=old, candidate=new))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          case_count=len(cases), passed=sum(r['match'] for r in results),
                          match=all(r['match'] for r in results),
                          device_access=False, results=results), indent=2))
    if not all(r['match'] for r in results):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
