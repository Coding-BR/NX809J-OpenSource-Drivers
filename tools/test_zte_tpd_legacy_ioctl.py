#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare legacy character-device commands with modeled callbacks."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from unicorn import UC_HOOK_CODE
from test_zte_tpd_ioctls import Ioctl, SYN, TCM, TEXT, arm


class LegacyIoctl(Ioctl):
    def __init__(self, path):
        super().__init__(path)
        start, _ = self.fn[self.functions[0]]
        self.uc.hook_add(UC_HOOK_CODE, self.configure, begin=start, end=start)

    def configure(self, uc, pc, size, ctx):
        uc.mem_write(SYN + 0x582, bytes([self.connected]))
        uc.mem_write(TCM + 0x20c, struct.pack("<I", self.delay))

    def helper(self, uc, pc, size, name):
        super().helper(uc, pc, size, name)
        if name == "syna_tcm_reset":
            uc.reg_write(arm.UC_ARM64_REG_X0, self.reset_result & 0xffffffffffffffff)

    def check(self, opcode, arg, present, connected, firmware, reset_result, callback_result, delay):
        self.connected, self.delay, self.reset_result = connected, delay, reset_result
        result = self.run(opcode, arg, present, callback_result, 0, (0, 0), (0, 0), firmware)
        return result, bytes(self.uc.mem_read(SYN + 0x582, 3))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for n in ("stock", "candidate"):
        p.add_argument("--" + n, type=Path, required=True)
    a = p.parse_args()
    old, new = (LegacyIoctl(path) for path in (a.stock, a.candidate))
    cases = []
    for connected, firmware, reset, callback, delay in itertools.product(
            (0, 1), (0, 1, 2), (0, -5), (0, -5), (0, 25, 0xffffffff)):
        cases.append((0, 0, True, connected, firmware, reset, callback, delay))
    for arg, present, result in itertools.product((0, 1, 2, 255, 0xffffffffffffffff),
                                                   (False, True), (0, -5)):
        cases.append((1, arg, present, 1, 0, 0, result, 0))
    for opcode in range(2, 17):
        cases.append((opcode, 0, True, 1, 0, 0, 0, 0))
    for case in cases:
        x, y = (model.check(*case) for model in (old, new))
        if x != y:
            raise AssertionError((case, x, y))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=len(cases), passed=len(cases), match=True, device_access=False,
                          scope="Legacy commands 0 through 16, callback results and state modeled."), indent=2))


if __name__ == "__main__":
    main()
