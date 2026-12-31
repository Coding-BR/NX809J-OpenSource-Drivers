#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare TouchComm command dispatch with simulated transport and buffer copy."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from unicorn import arm64_const as arm
from test_zte_tpd_gestures import Touch, TEXT, STACK, STUB, INPUT, STOP

TASK = 0xb00000
DEV, TRANSPORT = TASK + 0x2000, TASK + 0x5000
WRITE = STUB + 0x800


class Command(Touch):
    functions = ('syna_tcm_send_command',)
    services = {'_printk': 0, '__stack_chk_fail': 0}

    def __init__(self, path):
        super().__init__(path)
        uc = self.uc
        uc.mem_map(TASK, 0x10000)
        uc.mem_map(INPUT, 0x1000)
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, TASK)
        uc.mem_write(TASK + 0x710, struct.pack('<Q', 0x12345678))
        uc.mem_write(WRITE - 4, struct.pack('<II', 0x24203a8e, 0xd65f03c0))
        uc.hook_add(UC_HOOK_CODE, self.callback, begin=WRITE, end=WRITE)
        with path.open('rb') as stream:
            elf = ELFFile(stream)
            symbols = elf.get_section_by_name('.symtab').get_symbol_by_name('syna_tcm_buf_copy') or []
            if not symbols:
                raise ValueError('Missing buffer copy')
            for sym in symbols:
                address = TEXT + sym['st_value']
                uc.mem_write(address, struct.pack('<I', 0xd65f03c0))
                uc.hook_add(UC_HOOK_CODE, self.copy, begin=address, end=address)

    def service(self, uc, pc, size, ctx):
        if pc not in self.stubs:
            return
        if self.stubs[pc] != '_printk':
            raise ValueError('Unexpected stack check failure')
        uc.reg_write(arm.UC_ARM64_REG_X0, 0)

    def callback(self, uc, pc, size, ctx):
        args = tuple(uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(6))
        self.calls.append(('write', args[0], args[1] & 0xffffffff, args[2],
                           args[3] & 0xffffffff, args[5] & 0xffffffff))
        uc.mem_write(args[4], bytes((self.code,)))
        uc.reg_write(arm.UC_ARM64_REG_X0, self.write_result & 0xffffffffffffffff)

    def copy(self, uc, pc, size, ctx):
        self.calls.append(('copy', uc.reg_read(arm.UC_ARM64_REG_X0),
                           uc.reg_read(arm.UC_ARM64_REG_X1)))
        uc.reg_write(arm.UC_ARM64_REG_X0, self.copy_result & 0xffffffffffffffff)

    def run(self, delay, flags, timing, write, code, output, buffers, copy, null,
            transport=True, callback=True):
        uc = self.uc
        self.calls = []
        self.write_result, self.code, self.copy_result = write, code, copy
        uc.mem_write(DEV, bytes(0x1000))
        uc.mem_write(DEV + 0x48, struct.pack('<Q', TRANSPORT if transport else 0))
        uc.mem_write(TRANSPORT + 0x14, bytes((flags,)))
        uc.mem_write(DEV + 0x20c, struct.pack('<I', timing))
        uc.mem_write(DEV + 0x398, struct.pack('<Q', WRITE if callback else 0))
        if buffers == 2:
            uc.mem_write(DEV + 0x10c, struct.pack('<I', 9))
            uc.mem_write(DEV + 0x154, struct.pack('<I', 12))
        uc.mem_write(INPUT + 0x100, b'\xff')
        args = (0 if null else DEV, 0x183, INPUT, 7, INPUT + 0x100 if output else 0,
                INPUT + 0x200 if buffers else 0, delay)
        for i, value in enumerate(args):
            uc.reg_write(arm.UC_ARM64_REG_X0 + i, value)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
        uc.emu_start(self.fn['syna_tcm_send_command'][0], STOP, count=3000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Command did not return')
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff,
                self.calls, bytes(uc.mem_read(INPUT + 0x100, 1)).hex())


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        ap.add_argument('--' + name, type=Path, required=True)
    args = ap.parse_args()
    stock, candidate = Command(args.stock), Command(args.candidate)
    cases = itertools.product((0, 7), (0, 1), (0, 20), (0, -5),
                              (0, 1, 15, 16, 254, 255), (False, True),
                              (0, 1, 2), (0, -5), (False, True))
    failures, count = [], 0
    for case in cases:
        count += 1
        old, new = stock.run(*case), candidate.run(*case)
        if old != new:
            failures.append(dict(case=case, stock=old, candidate=new))
    guards = ((0, False, True), (7, True, False), (0, True, False))
    for delay, transport, callback in guards:
        result, calls, status = candidate.run(delay, 0, 20, 0, 1, True, 2, 0, False,
                                               transport, callback)
        assert (result, calls, status) == (0xffffff0f, [], 'ff')
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          match=not failures, passed=count-len(failures), case_count=count,
                          failures=failures[:8], invalid_transport_guard_cases=len(guards), device_access=False,
                          scope='Command timing, transport callback, status and response buffer selection; copy is simulated'), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
