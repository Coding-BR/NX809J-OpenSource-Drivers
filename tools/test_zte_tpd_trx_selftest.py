#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the TRX self-test wrapper with mocked ARM64 services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from test_zte_tpd_gestures import Touch, TEXT, STACK, STOP, arm

MEM = 0xb00000
TCM, ITEM, LIMIT, DATA, LIMIT_DATA, OUTPUT, DEV = (MEM+i*0x1000 for i in range(7))
FUNCTION = 'syna_tcm_testing_trx_trx_short'
COPY = ('syna_tcm_buf_copy', 'syna_tcm_buf_copy_0')
CHECK = 'syna_tcm_testing_check_array_data'


def put(uc, addr, fmt, *values):
    uc.mem_write(addr, struct.pack(fmt, *values))


class Trx(Touch):
    functions = (FUNCTION,)
    services = dict.fromkeys(('_printk', '__mutex_init', 'syna_tcm_run_production_test',
                              'syna_request_managed_device', 'devm_kfree', '__stack_chk_fail', *COPY, CHECK), 0)

    def __init__(self, path):
        super().__init__(path)
        self.uc.mem_map(MEM, 0x10000)
        with path.open('rb') as stream:
            syms = ELFFile(stream).get_section_by_name('.symtab')
            # Stock uses direct calls to local functions without relocations.
            copies = syms.get_symbol_by_name('syna_tcm_buf_copy')
            addresses = [TEXT+s['st_value'] for s in copies]
            address = TEXT+0x1745c if TEXT+0x1745c in addresses else addresses[0]
            check = TEXT + syms.get_symbol_by_name(CHECK)[0]['st_value']
        for addr, name in ((address, COPY[0]), (check, CHECK)):
            self.uc.mem_write(addr, struct.pack('<I', 0xd65f03c0))
            self.uc.hook_add(UC_HOOK_CODE, self.direct, begin=addr, end=addr, user_data=name)

    def string(self, address):
        return bytes(self.uc.mem_read(address, 256)).split(b'\0', 1)[0].decode()

    def direct(self, uc, pc, size, name):
        self.handle(uc, name)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def service(self, uc, pc, size, ctx):
        self.handle(uc, self.stubs[pc])

    def handle(self, uc, name):
        x = [uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(4)]
        result = 0
        if name == '__stack_chk_fail':
            raise ValueError('Stack canary failure')
        if name == '__mutex_init':
            pass
        elif name == '_printk':
            fmt, caller = self.string(x[0]), self.string(x[1])
            extra = self.string(x[2]) if 'Result = %s' in fmt else (
                x[2] & 0xffffffff if '%d' in fmt else None)
            self.calls.append(('log', fmt, caller, extra))
        elif name == 'syna_tcm_run_production_test':
            self.calls.append((name, x[0], x[1] & 0xff, x[3] & 0xffffffff))
            put(uc, x[2], '<QII', DATA if self.has_data else 0, 8, 8)
            put(uc, x[2]+0x40, '<B', self.depth)
            result = self.test_result
        elif name in COPY:
            self.calls.append(('copy', x[0], bytes(uc.mem_read(x[1], 16))))
        elif name == CHECK:
            self.calls.append(('check', x[0], x[1] & 0xffffffff, x[2], x[3] & 0xffffffff))
            result = int(self.check_result)
        elif name == 'syna_request_managed_device':
            self.calls.append((name,))
            result = DEV if self.has_dev else 0
        elif name == 'devm_kfree':
            self.calls.append((name, x[0], x[1]))
        else:
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run(self, dual, test_result, limit, output, has_dev, depth, has_data, check_result,
            missing=None):
        self.test_result, self.has_dev, self.depth = test_result, has_dev, depth
        self.has_data, self.check_result, self.calls = has_data, check_result, []
        uc = self.uc
        uc.mem_write(MEM, bytes(0x10000))
        put(uc, ITEM+0x10, '<B', 1)
        put(uc, ITEM+0x38, '<Q', LIMIT if limit else 0)
        put(uc, ITEM+0xd8, '<Q', OUTPUT if output else 0)
        put(uc, LIMIT, '<QII', LIMIT_DATA if limit == 2 else 0, 8, 8)
        for reg, val in ((arm.UC_ARM64_REG_SP_EL0, STACK+0x1000),
                         (arm.UC_ARM64_REG_X0, 0 if missing == 'tcm' else TCM),
                         (arm.UC_ARM64_REG_X1, 0 if missing == 'item' else ITEM),
                         (arm.UC_ARM64_REG_X2, int(dual)), (arm.UC_ARM64_REG_X30, STOP),
                         (arm.UC_ARM64_REG_SP, STACK+0x3ff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.fn[FUNCTION][0], STOP, count=30000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('TRX self-test did not return')
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff,
                bytes(uc.mem_read(ITEM+0x10, 1)), self.calls.copy())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--'+name, type=Path, required=True)
    a = p.parse_args()
    old, new = Trx(a.stock), Trx(a.candidate)
    count, failures = 0, []
    for case in itertools.product((False, True), (-5, 0, 7), (0, 1, 2),
                                  (False, True), (False, True), (0, 1),
                                  (False, True), (False, True)):
        count += 1
        x, y = old.run(*case), new.run(*case)
        if x != y:
            failures.append(dict(case=case, stock=x, candidate=y))
            if len(failures) == 3:
                break
    guards = [new.run(False, 0, 0, False, False, 0, False, False, missing=m) ==
              (0xffffff5f, b'\x01', []) for m in ('tcm', 'item')]
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-len(failures), match=not failures,
                          invalid_input_guards_passed=sum(guards), invalid_input_guard_cases=len(guards),
                          failures=failures, device_access=False,
                          scope='TRX self-test sequencing, result and buffer cleanup with mocked services'),
                     indent=2))
    if failures or not all(guards):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
