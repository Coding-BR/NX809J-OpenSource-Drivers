#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare report FIFO and IRQ handling with simulated kernel services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from unicorn import arm64_const as arm
from test_zte_tpd_gestures import Touch, TEXT, BSS, DATA, STACK, STUB, STOP

TASK = 0xb00000
CTX, HW, DEV, PAYLOAD, NODE, POOL = (TASK + n for n in (0x2000, 0x5000, 0x6000, 0x8000, 0xa000, 0x10000))
IRQ = STUB + 0x800


def put64(uc, addr, value):
    uc.mem_write(addr, struct.pack('<Q', value))


def put32(uc, addr, value):
    uc.mem_write(addr, struct.pack('<I', value))


class Reports(Touch):
    stub_stride = 8
    functions = ('syna_cdev_process_reports',)
    services = dict.fromkeys(('_printk', 'syna_request_managed_device', 'devm_kmalloc',
                             'devm_kfree', 'memcpy', 'mutex_lock', 'mutex_unlock',
                             '__list_del_entry_valid_or_report', '__list_add_valid_or_report',
                             'kfree', '__kmalloc_cache_noprof', '__kmalloc_noprof',
                             'ktime_get_real_ts64', '__wake_up', '__fortify_panic',
                             '__stack_chk_fail', 'kmalloc_caches', 'platform_device_alloc'), 0)
    extra_sections = (('.codetag.alloc_tags', 0xc00000),)

    def __init__(self, path):
        super().__init__(path)
        uc = self.uc
        uc.mem_map(TASK, 0x40000)
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, TASK)
        put64(uc, TASK + 0x710, 0x12345678)
        uc.mem_write(IRQ - 4, struct.pack('<II', 0x342e61b1, 0xd65f03c0))
        uc.hook_add(UC_HOOK_CODE, self.irq, begin=IRQ, end=IRQ)
        with path.open('rb') as f:
            syms = ELFFile(f).get_section_by_name('.symtab')
            # Stock globals are section-relative relocations without source names.
            def addr(name, fallback):
                items = syms.get_symbol_by_name(name)
                return BSS + items[0]['st_value'] if items else fallback
            self.header = addr('qword_31700', BSS + 0x870)
            self.limit = addr('qword_31708', BSS + 0x878)
            items = syms.get_symbol_by_name('syna_cdev_push_data_to_fifo_pre_remaining_frames')
            self.previous = BSS + items[0]['st_value'] if items else DATA + 0x364

    def irq(self, uc, pc, size, ctx):
        self.calls.append(('irq', uc.reg_read(arm.UC_ARM64_REG_X0),
                           uc.reg_read(arm.UC_ARM64_REG_X1) & 0xffffffff))
        uc.reg_write(arm.UC_ARM64_REG_X0, 0)

    def service(self, uc, pc, size, ctx):
        if pc not in self.stubs:
            return
        name = self.stubs[pc]
        a, b, c = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
        result = 0
        if name == 'syna_request_managed_device':
            self.requests += 1
            result = 0 if self.requests == self.fail_request else DEV + 0x1000
        elif name in ('devm_kmalloc', '__kmalloc_cache_noprof', '__kmalloc_noprof'):
            self.allocs += 1
            length = b if name != '__kmalloc_noprof' else a
            self.calls.append(('alloc', name, length))
            result = 0 if self.allocs == self.fail_alloc else POOL + self.allocs * 0x1000
            if result:
                uc.mem_write(result, bytes(0x1000))
        elif name == 'memcpy':
            if c:
                uc.mem_write(a, bytes(uc.mem_read(b, c)))
            result = a
        elif name == 'ktime_get_real_ts64':
            uc.mem_write(a, struct.pack('<QQ', 123, 456))
        elif name in ('mutex_lock', 'mutex_unlock', '__wake_up', 'kfree', 'devm_kfree'):
            self.calls.append((name, a if name in ('kfree', 'devm_kfree', '__wake_up') else 0,
                               b if name == 'devm_kfree' else 0))
        elif name in ('__list_del_entry_valid_or_report', '__list_add_valid_or_report',
                      '__fortify_panic', '__stack_chk_fail'):
            raise ValueError('Unexpected invalid operation: ' + name)
        elif name not in ('_printk',):
            raise ValueError('Unexpected service: ' + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result)

    def run(self, header, payload, count, limit, irq, fail_alloc, fail_request, null, previous=0, mode=1):
        uc = self.uc
        self.calls, self.allocs, self.requests = [], 0, 0
        self.fail_alloc, self.fail_request = fail_alloc, fail_request
        uc.mem_write(CTX, bytes(0x20000))
        uc.mem_write(self.header, struct.pack('<Q', (header << 32) | (mode << 16)))
        put32(uc, self.limit, limit)
        put32(uc, self.previous, previous)
        put64(uc, CTX, DEV)
        put64(uc, CTX + 0x270, HW)
        put64(uc, HW + 0x40, IRQ if irq else 0)
        uc.mem_write(DEV + 0x382, b'\x42\x43')
        uc.mem_write(PAYLOAD, b'abcdef')
        put32(uc, CTX + 0x4f0, count)
        head = CTX + 0x4f8
        put64(uc, head, NODE if count >= 1200 else head)
        put64(uc, head + 8, NODE if count >= 1200 else head)
        if count >= 1200:
            put64(uc, NODE, head)
            put64(uc, NODE + 8, head)
            put64(uc, NODE + 16, NODE + 0x100)
        args = (0x22, 0 if null == 1 else PAYLOAD, payload, 0 if null == 2 else CTX)
        for i, value in enumerate(args):
            uc.reg_write(arm.UC_ARM64_REG_X0 + i, value)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
        uc.emu_start(self.fn['syna_cdev_process_reports'][0], STOP, count=5000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Report processing did not return')
        snapshots = tuple(bytes(uc.mem_read(POOL + i * 0x1000, 0x100)).hex()
                          for i in range(1, self.allocs + 1))
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls,
                bytes(uc.mem_read(CTX + 0x4f0, 24)).hex(), snapshots,
                bytes(uc.mem_read(self.previous, 4)).hex())


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        ap.add_argument('--' + name, type=Path, required=True)
    args = ap.parse_args()
    stock, candidate = Reports(args.stock), Reports(args.candidate)
    basic = itertools.product((0, 3, 5), (0, 1, 6), (0, 1, 1199, 1200), (0, 1, 2, 1201),
                              (False, True), (0, 1, 2, 3, 4), (0, 1, 2, 3), (0, 1, 2))
    extra = ((h, p, n, limit, irq, 0, 0, 0, previous, mode)
             for h, p, n, limit, irq, previous, mode in itertools.product(
                 (3, 5), (0, 1, 6), (0, 1199, 1200), (0, 1, 1201),
                 (False, True), (0, 1200), (1, 2)))
    cases = itertools.chain(basic, extra)
    failures, count, cleanup_cases = [], 0, 0
    for case in cases:
        count += 1
        old, new = stock.run(*case), candidate.run(*case)
        # On a failed queue-data allocation stock leaks the preceding node.
        # Require the candidate to free exactly that node before comparing.
        if (candidate.fail_alloc and candidate.allocs == candidate.fail_alloc
                and any(c[:2] == ('alloc', '__kmalloc_noprof') for c in new[1])):
            node = POOL + (candidate.fail_alloc - 1) * 0x1000
            cleanup = ('kfree', node, 0)
            if cleanup in new[1] and cleanup not in old[1]:
                new = (new[0], [c for c in new[1] if c != cleanup], *new[2:])
                cleanup_cases += 1
        if old != new:
            failures.append(dict(case=case, stock=old, candidate=new))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          match=not failures, passed=count-len(failures), case_count=count,
                          intentional_node_cleanup_cases=cleanup_cases,
                          failures=failures[:3], device_access=False,
                          scope='Report framing, FIFO, allocation failures and IRQ callback with simulated services'), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
