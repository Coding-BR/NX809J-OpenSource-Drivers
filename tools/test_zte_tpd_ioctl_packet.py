#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare native ioctl argument copies and short-copy handling."""
import argparse
import hashlib
import itertools
import json
import struct
from pathlib import Path

from unicorn import UC_HOOK_CODE
from test_zte_tpd_ioctls import Ioctl, USER, PARAM, SYN, arm


class Packet(Ioctl):
    def __init__(self, path):
        super().__init__(path)
        start, _ = self.fn[self.functions[0]]
        self.uc.hook_add(UC_HOOK_CODE, self.setup, begin=start, end=start)

    def setup(self, uc, pc, size, ctx):
        head = SYN + 0x4f8
        uc.mem_write(head, struct.pack('<QQ', head, head))
        if self.opcode == 18:
            # The IRQ request is a four-byte value.
            uc.mem_write(USER, struct.pack('<IIQ', 4, 4, PARAM))
            uc.mem_write(PARAM, struct.pack('<I', 1))

    def service(self, uc, pc, size, ctx):
        name = self.stubs.get(pc)
        x, y, n = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(3))
        if name in ('__arch_copy_from_user', 'raw_copy_from_user') and y == USER:
            remainder = min(n, self.from_remaining)
            self.calls.append(('copy_from', n))
            if n > remainder:
                uc.mem_write(x, bytes(uc.mem_read(y, n-remainder)))
            uc.reg_write(arm.UC_ARM64_REG_X0, remainder)
        elif name in ('__arch_copy_to_user', 'raw_copy_to_user') and x == USER:
            remainder = min(n, self.to_remaining)
            self.calls.append(('copy_to', n))
            if n > remainder:
                uc.mem_write(x, bytes(uc.mem_read(y, n-remainder)))
            uc.reg_write(arm.UC_ARM64_REG_X0, remainder)
        else:
            super().service(uc, pc, size, ctx)

    def check_packet(self, opcode, from_remaining, to_remaining):
        self.opcode = opcode
        self.from_remaining, self.to_remaining = from_remaining, to_remaining
        return self.run(opcode, 0, True, 0, 1, (0, 0), (8, 16))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for n in ('stock', 'candidate'):
        p.add_argument('--'+n, type=Path, required=True)
    a = p.parse_args()
    old, new = (Packet(path) for path in (a.stock, a.candidate))
    count = 0
    for case in itertools.product((16, 17, 18, 25), (0, 1, 8, 16), (0, 1, 8, 16)):
        x, y = (m.check_packet(*case) for m in (old, new))
        if x != y:
            raise AssertionError((case, x[:2], y[:2], [i for i in range(2, len(x)) if x[i] != y[i]]))
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope='Native ioctl envelope with modeled partial user copies.'), indent=2))


if __name__ == '__main__':
    main()
