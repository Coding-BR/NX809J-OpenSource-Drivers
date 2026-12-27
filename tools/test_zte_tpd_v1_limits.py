#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare TouchComm v1 transfer limit setup against the stock module."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from unicorn import arm64_const as arm
from test_zte_tpd_gestures import Touch, DEVICE, STACK, STOP


class Limits(Touch):
    functions = ('syna_tcm_v1_set_up_max_rw_size', 'syna_tcm_v1_check_max_rw_size')
    services = {'_printk': 0}

    def service(self, uc, pc, size, context):
        if self.stubs[pc] != '_printk':
            raise ValueError(self.stubs[pc])
        uc.reg_write(arm.UC_ARM64_REG_X0, 0)

    def run(self, function, version, identify, host_write, host_read, write, read, request):
        uc = self.uc
        uc.mem_write(DEVICE, bytes(256))
        uc.mem_write(DEVICE + 0x38, struct.pack('<IIII', write, read, host_write, host_read))
        uc.mem_write(DEVICE + 0x80, bytes((version,)))
        uc.mem_write(DEVICE + 0x96, struct.pack('<H', identify))
        for reg, value in ((arm.UC_ARM64_REG_X0, DEVICE), (arm.UC_ARM64_REG_X1, request[0]),
                           (arm.UC_ARM64_REG_X2, request[1]), (arm.UC_ARM64_REG_X30, STOP),
                           (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn[function][0], STOP, count=2000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError('Limit setup did not return')
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff,
                bytes(uc.mem_read(DEVICE + 0x38, 16)).hex())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        parser.add_argument('--' + name, required=True, type=Path)
    args = parser.parse_args()
    stock, candidate = Limits(args.stock), Limits(args.candidate)
    failures, count = [], 0
    for values in itertools.product(Limits.functions, (0, 1), (0, 16, 64, 256),
                                    (0, 32, 128), (0, 24, 96),
                                    ((0, 0), (16, 32), (128, 64)),
                                    ((0, 0), (16, 64), (64, 16), (256, 128))):
        function, version, identify, host_write, host_read, initial, request = values
        case = (function, version, identify, host_write, host_read, *initial, request)
        old, new = stock.run(*case), candidate.run(*case)
        count += 1
        if old != new:
            failures.append(dict(case=case, stock=old, candidate=new))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          match=not failures, passed=count-len(failures), case_count=count,
                          failures=failures[:8], device_access=False,
                          scope='Version, identification and host transfer limits'), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
