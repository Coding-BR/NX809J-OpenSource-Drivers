#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare frame retrieval with modeled wait, copy and queue services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_frame_consume import Consume, NODE, DATA
from test_zte_tpd_ioctls import SYN, PARAM, arm


class GetFrame(Consume):
    def configure(self, uc, pc, size, ctx):
        super().configure(uc, pc, size, ctx)
        uc.mem_write(PARAM, struct.pack('<I', self.timeout))

    def service(self, uc, pc, size, ctx):
        name = self.stubs.get(pc)
        if name in ('msecs_to_jiffies', '__msecs_to_jiffies', 'init_wait_entry',
                    'prepare_to_wait_event', 'schedule_timeout', 'finish_wait'):
            x = uc.reg_read(arm.UC_ARM64_REG_X0)
            self.calls.append((name, x if name in ('msecs_to_jiffies',
                              '__msecs_to_jiffies', 'schedule_timeout') else 0))
            result = x if name in ('msecs_to_jiffies', '__msecs_to_jiffies') else 0
            if name == 'prepare_to_wait_event' and self.signal:
                result = -512
            if name == 'schedule_timeout' and self.wake:
                head = SYN + 0x4f8
                uc.mem_write(head, struct.pack('<QQ', NODE, NODE))
                uc.mem_write(NODE, struct.pack('<QQQII', head, head, DATA, self.size, 0))
                uc.mem_write(DATA, bytes(range(32)))
                uc.mem_write(SYN + 0x4f0, struct.pack('<I', 1))
                result = 1
            uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)
        else:
            super().service(uc, pc, size, ctx)

    def check_frame(self, ready, timeout, signal, wake, size, capacity, remainder):
        self.nodes = int(ready)
        self.count = int(ready)
        self.size, self.capacity, self.remainder = size, capacity, remainder
        self.irq, self.limit = 0, 2
        self.timeout, self.signal, self.wake = timeout, signal, wake
        out = self.run(21, 0, True, 0, 0, (0, 0), (8, 16))
        return out, bytes(self.uc.mem_read(SYN + 0x4f0, 24)), bytes(self.uc.mem_read(NODE, 0x80))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate'):
        p.add_argument('--' + name, required=True, type=Path)
    a = p.parse_args()
    stock, candidate = GetFrame(a.stock), GetFrame(a.candidate)
    count = 0
    for case in itertools.product((False, True), (0, 1, 5, 100), (False, True),
                                  (False, True), (1, 4, 8), (0, 4, 8), (0, 1)):
        x, y = (m.check_frame(*case) for m in (stock, candidate))
        if x != y:
            raise AssertionError((case, x, y))
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope='Frame retrieval with modeled scheduler, user copies and queue services.'), indent=2))


if __name__ == '__main__':
    main()
