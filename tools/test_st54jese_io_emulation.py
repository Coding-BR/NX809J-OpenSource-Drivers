#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare ST54J read/write paths and verify rejection after detach."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_st54jese_ioctl_emulation import IoctlModule
from test_soc_fan_emulation import MEM


class IoModule(IoctlModule):
    def scenario_io(self, case):
        self.case, self.events, self.refs = case, [], 0
        self.now, self.gpios = 100000000, {}
        self.allocs, self.alloc_index, self.copy_index = set(), 0, {"from": 0, "to": 0}
        self.put(MEM, bytes(0x10000))
        filp, data, spi, user = (MEM + x for x in (0x2000, 0x4000, 0x5000, 0x9000))
        tx, rx = MEM + 0x3000, MEM + 0x3800
        self.u32(self.symbols["bufsiz"], 32)
        self.u64(filp + 0x20, data)
        self.u64(data + 8, spi if case["connected"] else 0)
        self.u64(data + 0x60, tx)
        self.u64(data + 0x68, rx)
        self.u32(data + 0x78, 1000000)
        self.put(user, bytes(range(64)))
        op = "st54spi_" + case["operation"]
        ret = self.invoke(op, filp, user, case["length"], 0) & 0xffffffff
        return ret, self.events, tuple(bytes(self.uc.mem_read(p, 32)).hex() for p in (user, tx, rx))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    stock, candidate = IoModule(args.stock), IoModule(args.candidate)
    connected_cases = detached_cases = 0
    for operation, length, status, copy_fail in itertools.product(
            ("read", "write"), (0, 1, 16, 32, 33), (0, -5), (False, True)):
        case = dict(operation=operation, length=length, status=status, connected=True,
                    copy_from_fail_at=1 if copy_fail else None,
                    copy_to_fail_at=1 if copy_fail else None)
        left, right = stock.scenario_io(case), candidate.scenario_io(case)
        assert left == right, (case, left, right)
        connected_cases += 1
        case["connected"] = False
        right = candidate.scenario_io(case)
        expected = -90 if length > 32 else -108
        assert right[0] == (expected & 0xffffffff) and not right[1], (case, right)
        detached_cases += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          connected_cases=connected_cases, detached_cases=detached_cases,
                          unexpected_differences=0,
                          limitations=["SPI, user copies and locks are mocked",
                                       "Detached calls are checked against expected errors",
                                       "No real hardware or concurrent scheduling"]), indent=2))


if __name__ == "__main__":
    main()
