#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare modern IRQ ioctl state, callbacks and user copies."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from test_zte_tpd_ioctls import Ioctl, SYN, TCM, HW, USER, PARAM, arm
from test_zte_tpd_gestures import BSS, DATA


class ModernIRQ(Ioctl):
    def __init__(self, path):
        super().__init__(path)
        start, _ = self.fn[self.functions[0]]
        self.uc.hook_add(UC_HOOK_CODE, self.configure, begin=start, end=start)
        self.uc.hook_add(UC_HOOK_MEM_WRITE, self.record_write, begin=BSS, end=DATA+0x100000-1)

    def configure(self, uc, pc, size, ctx):
        uc.mem_write(SYN + 0x582, bytes([self.connected]))
        uc.mem_write(SYN + 0x57c, struct.pack("<I", self.power))
        uc.mem_write(HW + 0xbc, bytes([self.irq_state]))
        uc.mem_write(TCM + 0x20c, struct.pack("<I", self.delay))
        uc.mem_write(USER, struct.pack("<IIQ", self.length, self.capacity, PARAM))
        uc.mem_write(PARAM, struct.pack("<I", self.request))

    def record_write(self, uc, access, address, size, value, ctx):
        self.writes.append((size, value & ((1 << (size * 8)) - 1)))

    def service(self, uc, pc, size, ctx):
        name = self.stubs.get(pc)
        if name in ("__arch_copy_from_user", "raw_copy_from_user"):
            y = uc.reg_read(arm.UC_ARM64_REG_X1)
            n = uc.reg_read(arm.UC_ARM64_REG_X2)
            if y == PARAM and self.copy_fail:
                self.calls.append(("payload_copy_failed", n))
                uc.reg_write(arm.UC_ARM64_REG_X0, n)
                return
        super().service(uc, pc, size, ctx)

    def check(self, request, irq_state, connected, power, present, result, delay, length, capacity, copy_fail):
        self.request, self.irq_state, self.connected = request, irq_state, connected
        self.power, self.delay = power, delay
        self.length, self.capacity, self.copy_fail = length, capacity, copy_fail
        self.writes = []
        outcome = self.run(18, 0, present, result, 0, (0, 0), (0, 0))
        return outcome, self.writes[:]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for n in ("stock", "candidate"):
        p.add_argument("--" + n, type=Path, required=True)
    a = p.parse_args()
    old, new = (ModernIRQ(path) for path in (a.stock, a.candidate))
    cases = itertools.product((0, 1, 2, 25, 0xffffffff), (0, 1, 2), (0, 1), (0, 3),
                              (False, True), (0, -5), (0, 12), ((3, 4), (4, 3), (4, 4)),
                              (False, True))
    count = 0
    for req, irq, conn, power, present, result, delay, sizes, fail in cases:
        case = req, irq, conn, power, present, result, delay, *sizes, fail
        x, y = (m.check(*case) for m in (old, new))
        if x != y:
            raise AssertionError((case, x, y))
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope="Modern IRQ command, callbacks, user copies and global writes modeled."), indent=2))


if __name__ == "__main__":
    main()
