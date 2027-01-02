#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the complete send path with modeled short user copies."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_zte_tpd_send_buffer import BufferSend
from test_zte_tpd_ioctls import PARAM, arm


class Message(BufferSend):
    def service(self, uc, pc, size, ctx):
        name = self.stubs.get(pc)
        x, y, n = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(3))
        if name in ('__arch_copy_from_user', 'raw_copy_from_user') and y == PARAM:
            remaining = min(n, self.from_remaining)
            self.calls.append(('copy_from', n))
            if n > remaining:
                uc.mem_write(x, bytes(uc.mem_read(y, n-remaining)))
            uc.reg_write(arm.UC_ARM64_REG_X0, remaining)
        elif name in ('__arch_copy_to_user', 'raw_copy_to_user') and x == PARAM:
            remaining = min(n, self.to_remaining)
            self.calls.append(('copy_to', n))
            if n > remaining:
                uc.mem_write(x, bytes(uc.mem_read(y, n-remaining)))
            uc.reg_write(arm.UC_ARM64_REG_X0, remaining)
        else:
            super().service(uc, pc, size, ctx)

    def check_copies(self, capacity, prefix, request, from_remaining, to_remaining):
        self.from_remaining, self.to_remaining = from_remaining, to_remaining
        return self.check_buffer(capacity, prefix, request, 0, False, 0)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for n in ('stock', 'candidate'):
        p.add_argument('--'+n, type=Path, required=True)
    a = p.parse_args()
    old, new = (Message(path) for path in (a.stock, a.candidate))
    count = 0
    for case in itertools.product((0, 32), (0, 2, 3), (5, 8, 16), (0, 1, 8), (0, 1, 8)):
        x, y = (m.check_copies(*case) for m in (old, new))
        if x != y:
            raise AssertionError((case, x[0][:2], y[0][:2], [i for i in range(1, len(x)) if x[i] != y[i]]))
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope='Complete send path with modeled partial user copies.'), indent=2))


if __name__ == '__main__':
    main()
