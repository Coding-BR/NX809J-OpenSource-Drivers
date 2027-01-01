#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare raw and noise self-test wrappers with mocked frame checks."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from test_zte_tpd_trx_selftest import Trx, Touch, TEXT, STACK, STOP, arm, put
from test_zte_tpd_trx_selftest import MEM, TCM, ITEM, LIMIT, DATA, LIMIT_DATA, OUTPUT, DEV

FUNCTIONS = ('syna_tcm_testing_full_raw', 'syna_tcm_testing_noise')
CHECKS = ('syna_tcm_testing_check_frame_data', 'syna_tcm_testing_check_frame_data_0')
COPY = ('syna_tcm_buf_copy', 'syna_tcm_buf_copy_1')
BOUNDS = tuple(f'syna_tcm_testing_{test}_check_{bound}_bound'
               for test in ('0500', '0A00') for bound in ('upper', 'lower'))


class FrameTest(Trx):
    functions = FUNCTIONS
    services = dict.fromkeys(('_printk', '__mutex_init', '__stack_chk_fail',
                              'syna_tcm_run_production_test', 'syna_request_managed_device',
                              'devm_kfree', *COPY, *CHECKS), 0)

    def __init__(self, path):
        Touch.__init__(self, path)
        self.uc.mem_map(MEM, 0x10000)
        with path.open('rb') as stream:
            syms = ELFFile(stream).get_section_by_name('.symtab')
            self.bounds = {TEXT+syms.get_symbol_by_name(n)[0]['st_value']: n for n in BOUNDS}
            # Direct stock calls have no relocation. Candidate calls use symbols.
            direct = {0x165e4: COPY[0], 0x17bcc: COPY[1],
                      0x16864: CHECKS[0], 0x17e4c: CHECKS[1]}
            stock = any(s['st_value'] == 0x163a4 for s in
                        syms.get_symbol_by_name(FUNCTIONS[1]))
        if stock:
            for offset, name in direct.items():
                address = TEXT+offset
                self.uc.mem_write(address, struct.pack('<I', 0xd65f03c0))
                self.uc.hook_add(UC_HOOK_CODE, self.direct, begin=address,
                                 end=address, user_data=name)

    def handle(self, uc, name):
        x = [uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(7)]
        if name in CHECKS:
            bound = self.bounds[x[4]]
            self.calls.append(('frame', x[0], x[1] & 0xffffffff, x[2] & 0xffffffff,
                               x[3] & 0xffffffff, bound, x[5], x[6] & 0xffffffff))
            result = self.checks['upper' in bound]
            uc.reg_write(arm.UC_ARM64_REG_X0, int(result))
        elif name in COPY:
            self.calls.append(('copy', x[0], bytes(uc.mem_read(x[1], 16))))
            uc.reg_write(arm.UC_ARM64_REG_X0, 0)
        else:
            super().handle(uc, name)

    def run_frame(self, raw, dual, test_result, primary, secondary, output,
                  has_dev, depth, upper_ok, lower_ok):
        uc = self.uc
        self.test_result, self.has_dev, self.depth = test_result, has_dev, depth
        self.has_data, self.checks, self.calls = True, {True: upper_ok, False: lower_ok}, []
        uc.mem_write(MEM, bytes(0x10000))
        put(uc, TCM+0x1c, '<II', 2, 4)
        put(uc, ITEM+0x10, '<B', 1)
        put(uc, ITEM+0x38, '<QQ', LIMIT if primary else 0, LIMIT+0x20 if secondary else 0)
        put(uc, ITEM+0xd8, '<Q', OUTPUT if output else 0)
        put(uc, LIMIT, '<QII', LIMIT_DATA if primary == 2 else 0, 8, 8)
        put(uc, LIMIT+0x20, '<QII', LIMIT_DATA+0x100 if secondary == 2 else 0, 8, 8)
        for reg, val in ((arm.UC_ARM64_REG_SP_EL0, STACK+0x1000),
                         (arm.UC_ARM64_REG_X0, TCM), (arm.UC_ARM64_REG_X1, ITEM),
                         (arm.UC_ARM64_REG_X2, int(dual)), (arm.UC_ARM64_REG_X30, STOP),
                         (arm.UC_ARM64_REG_SP, STACK+0x3ff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.fn[FUNCTIONS[0 if raw else 1]][0], STOP, count=30000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Frame self-test did not return')
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff,
                bytes(uc.mem_read(ITEM+0x10, 1)), self.calls.copy())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--'+name, type=Path, required=True)
    a = p.parse_args()
    old, new = FrameTest(a.stock), FrameTest(a.candidate)
    count, failed = 0, []
    for case in itertools.product((False, True), (False, True), (-5, 0, 7),
                                  (0, 1, 2), (0, 1, 2), (False, True),
                                  (False, True), (0, 1), (False, True), (False, True)):
        x, y = old.run_frame(*case), new.run_frame(*case)
        count += 1
        if x != y:
            failed.append(dict(case=case, stock=repr(x), candidate=repr(y)))
            if len(failed) == 3:
                break
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-len(failed), match=not failed,
                          failures=failed, device_access=False,
                          scope='Raw and noise tests with mocked frame checks and cleanup'), indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
