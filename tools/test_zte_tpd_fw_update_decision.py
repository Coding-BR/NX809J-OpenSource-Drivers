#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare firmware update decisions with parsing and flashing mocked."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_buffer_copy import BufferCopy, MEM, STACK, STOP, arm

TCM, IMAGE, CONFIG = MEM+0x1000, MEM+0x3000, MEM+0x4000


def put(uc, address, fmt, *values):
    uc.mem_write(address, struct.pack(fmt, *values))


class Update(BufferCopy):
    extra_stubs = ('memset', 'memcmp', 'syna_tcm_parse_fw_image',
                   'syna_tcm_do_fw_update_ex', '__stack_chk_fail', '__fortify_panic')

    def __init__(self, path):
        super().__init__(path, 0, 'syna_tcm_do_fw_update')

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x = [uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(7)]
        result = 0
        if name == 'memset':
            if x[2] > 0x1000:
                raise ValueError('Unexpected memset size')
            uc.mem_write(x[0], bytes([x[1] & 255])*x[2])
            result = x[0]
        elif name == 'memcmp':
            a, b = bytes(uc.mem_read(x[0], x[2])), bytes(uc.mem_read(x[1], x[2]))
            result = (a > b) - (a < b)
        elif name == '_printk':
            def string(address):
                return bytes(uc.mem_read(address, 256)).split(b'\0', 1)[0].decode()
            fmt, caller = string(x[0]), string(x[1])
            extra = tuple(n & 0xffffffff for n in x[2:4]) if 'Device firmware ID' in fmt else ()
            self.calls.append(('log', fmt, caller, extra))
        elif name == 'syna_tcm_parse_fw_image':
            self.calls.append(('parse', x[0], x[1] & 0xffffffff))
            put(uc, x[2], '<I', x[1] & 0xffffffff)
            put(uc, x[2]+8, '<Q', x[0])
            put(uc, x[2]+0x78, '<Q', CONFIG if self.config_present else 0)
            put(uc, x[2]+0x80, '<I', self.config_size)
            result = self.parse_result
        elif name == 'syna_tcm_do_fw_update_ex':
            self.calls.append(('update', x[0], *(v & 0xffffffff for v in x[2:7]),
                               bytes(uc.mem_read(x[1], 0x310)).hex()))
            result = self.update_result
        else:
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run(self, case):
        (present, image_present, image_size, area, force, alternate, config_size,
         config_present, build_match, config_match, parse_result, update_result) = case
        uc = self.uc
        self.calls = []
        self.config_present = config_present
        self.config_size, self.parse_result, self.update_result = config_size, parse_result, update_result
        uc.mem_write(TCM, bytes(0x2000))
        uc.mem_write(CONFIG, bytes(0x100))
        put(uc, TCM+8, '<B', 2 if alternate else 1)
        put(uc, TCM+12, '<I', 0x12345678)
        put(uc, TCM+0x1e8, '<I', 123)
        uc.mem_write(TCM+0xc0, bytes(range(16)))
        put(uc, CONFIG+(16 if alternate else 14), '<I', 0x12345678 if build_match else 0x76543210)
        uc.mem_write(CONFIG+(20 if alternate else 18), bytes(range(16)) if config_match else bytes(16))
        args = (TCM if present else 0, IMAGE if image_present else 0, image_size, area, int(force))
        for i, value in enumerate(args):
            uc.reg_write(arm.UC_ARM64_REG_X0+i, value)
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK+0x1000)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK+0xfff0)
        uc.emu_start(self.start, STOP, count=30000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Update decision did not return')
        return uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        parser.add_argument('--'+name, type=Path, required=True)
    args = parser.parse_args()
    old, new = Update(args.stock), Update(args.candidate)
    cases = itertools.product((False, True), (False, True), (0, 10), (0, 0x12345678),
                              (False, True), (False, True), (0, 33, 34, 36, 64), (True,),
                              (False, True), (False, True), (-5, 0), (0, 7))
    count, failures = 0, []
    for case in cases:
        # The alternate layout needs 36 bytes. Stock can read beyond the
        # declared size at 34, so that case is covered by a candidate guard.
        if case[5] and case[6] == 34 and not case[4]:
            continue
        x, y = old.run(case), new.run(case)
        count += 1
        if x != y:
            failures.append(list(case))
            if len(failures) == 3:
                break
    guarded = (True, True, 10, 0, False, True, 34, True, True, True, 0, 7)
    null = (True, True, 10, 0, False, False, 36, False, True, True, 0, 7)
    guards = sum(new.run(case)[0] == 0xffffff0f for case in (guarded, null))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-len(failures), match=not failures,
                          failures=failures, invalid_input_guards_passed=guards,
                          invalid_input_guard_cases=2, device_access=False,
                          scope='Firmware selection and update arguments with mocked services'), indent=2))
    if failures or guards != 2:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
