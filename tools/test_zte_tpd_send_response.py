#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare command reply framing with modeled kernel services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from unicorn import arm64_const as arm
from test_zte_tpd_ioctl_send import SendIoctl, RESPONSE
from test_zte_tpd_ioctls import TCM, PARAM


class ReplyIoctl(SendIoctl):
    def command(self, uc, pc, size, ctx):
        reply = uc.reg_read(arm.UC_ARM64_REG_X5)
        super().command(uc, pc, size, ctx)
        pointer = RESPONSE if self.has_data else 0
        uc.mem_write(reply, struct.pack('<QII', pointer, self.reply_capacity, self.length))

    def setup(self, uc, pc, size, ctx):
        super().setup(uc, pc, size, ctx)
        uc.mem_write(TCM + 0x382, struct.pack('<HBB', 0x9372, 1, 0xa5))
        uc.mem_write(PARAM, bytes((0x42, self.declared, 0, 0x11, 0x22)) + bytes(27))

    def check(self, prefix, capacity, declared, length, reply_capacity, has_data, code, result):
        self.prefix, self.capacity, self.declared = prefix, capacity, declared
        self.length, self.reply_capacity, self.has_data = length, reply_capacity, has_data
        self.code, self.command_result = code, result
        out = self.run(22, 0, True, 0, 1, (0, 0), (8, 16))
        return out, bytes(self.uc.mem_read(0xb09000, 64))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--' + name, required=True, type=Path)
    a = p.parse_args()
    stock, candidate = (ReplyIoctl(path) for path in (a.stock, a.candidate))
    count = 0
    for case in itertools.product((0, 1, 2, 3, 4), (5, 8, 16), (0, 2, 8),
                                  (0, 1, 3, 8), (0, 4, 8), (False, True),
                                  (0, 1), (0, -5)):
        old, new = (m.check(*case) for m in (stock, candidate))
        if old != new:
            raise AssertionError((case, old, new))
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope='Command replies with modeled copies and response buffers.'), indent=2))


if __name__ == '__main__':
    main()
