#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare ghost diagnostic reads with modeled formatting and user copies."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct
from test_zte_tpd_edge_limit_read import EdgeRead, OUT, BUF, DEVICE, STACK, STOP, arm


class GhostRead(EdgeRead):
    functions = ("ghost_debug_read",)
    extra_sections = EdgeRead.extra_sections + ((".rodata", 0x1000000),)

    def service(self, uc, pc, size, context):
        if self.stubs[pc] != "snprintf":
            return super().service(uc, pc, size, context)
        x, y, z, w = (self.x(i) for i in range(4))
        fmt = self.cstring(z)
        assert b"%d" in fmt and 0 < y <= 4096
        n = w & 0xffffffff
        if n >= 0x80000000:
            n -= 0x100000000
        text = fmt % n
        uc.mem_write(x, text[:y-1] + b"\0")
        uc.reg_write(arm.UC_ARM64_REG_X0, len(text))

    def run(self, pattern, count, offset, fail, copy_fail):
        uc = self.uc
        self.events, self.fail, self.copy_fail = [], fail, copy_fail
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(DEVICE + 1169, bytes((pattern * i) & 255 for i in range(5)))
        for i in range(4):
            uc.mem_write(DEVICE + 1176 + 4*i, struct.pack("<I", (pattern * (0x12345678+i)) & 0xffffffff))
        uc.mem_write(BUF, bytes([0xa5])*4096)
        uc.mem_write(OUT, bytes([0xa5])*4096)
        uc.mem_write(OUT + 0x100, struct.pack("<Q", offset))
        uc.mem_write(STACK + 0x1000 + 1808, struct.pack("<Q", 0x123456789abcdef0))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK + 0x1000)
        for reg, val in ((arm.UC_ARM64_REG_X0, 0), (arm.UC_ARM64_REG_X1, OUT),
                         (arm.UC_ARM64_REG_X2, count), (arm.UC_ARM64_REG_X3, OUT+0x100),
                         (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK+0x3ff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.fn["ghost_debug_read"][0], STOP, count=40000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (self.x(0), bytes(uc.mem_read(OUT, 256)), bytes(uc.mem_read(OUT+0x100, 8)), tuple(self.events))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for n in ("stock", "candidate"):
        p.add_argument("--" + n, type=Path, required=True)
    a = p.parse_args()
    old, new = (GhostRead(path) for path in (a.stock, a.candidate))
    count = 0
    for case in itertools.product((0, 1, 2, 7, 127, 255, 0xffffffff), (0, 1, 32, 128, 1024),
                                  (0, 1), (False, True), (False, True)):
        x, y = (m.run(*case) for m in (old, new))
        if x != y:
            raise AssertionError((case, x[0], y[0], x[3], y[3], x[1][:80], y[1][:80]))
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope="Ghost diagnostic read formatting and user copies modeled."), indent=2))


if __name__ == "__main__":
    main()
