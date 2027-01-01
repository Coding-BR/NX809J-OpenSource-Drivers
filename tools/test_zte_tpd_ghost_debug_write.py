#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare ghost diagnostic writes with modeled parsing and user copies."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct
from test_zte_tpd_edge_limit_write import EdgeWrite, USER, DEVICE, STACK, STOP, arm


class GhostWrite(EdgeWrite):
    functions = ("ghost_debug_write",)

    def run(self, data, null, fail):
        uc = self.uc
        self.data, self.fail = data, fail
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(USER, data + b"\0")
        uc.mem_write(STACK + 0x1000 + 1808, struct.pack("<Q", 0x123456789abcdef0))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK + 0x1000)
        for reg, value in ((arm.UC_ARM64_REG_X0, 0), (arm.UC_ARM64_REG_X1, 0 if null else USER),
                           (arm.UC_ARM64_REG_X2, len(data)), (arm.UC_ARM64_REG_X3, 0),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn["ghost_debug_write"][0], STOP, count=50000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return self.x(0), bytes(uc.mem_read(DEVICE, 0x2000))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for n in ("stock", "candidate"):
        p.add_argument("--" + n, type=Path, required=True)
    a = p.parse_args()
    old, new = (GhostWrite(path) for path in (a.stock, a.candidate))
    inputs = (b"", b"1", b"25,20,5,8,35,9,3201,801,801", b"0,1,2,3,4,5,6,7,8,9",
              b"bad,1,,2,-1,4294967295,65536,123,456,789,900", b"+1,2,3\n",
              b"9" * 100, b"1," * 60, b"1\0,2,3", b",,,,,,,,,")
    count = 0
    for case in itertools.product(inputs, (False, True), (False, True)):
        x, y = (m.run(*case) for m in (old, new))
        if x != y:
            raise AssertionError((case, x[0], y[0], [i for i,(a,b) in enumerate(zip(x[1], y[1])) if a != b][:20]))
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope="Ghost diagnostic writes with modeled parsing and user copies."), indent=2))


if __name__ == "__main__":
    main()
