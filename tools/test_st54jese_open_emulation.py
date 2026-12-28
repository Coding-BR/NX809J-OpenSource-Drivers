#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare ST54J open/release with a mocked device list and allocator."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_st54jese_ioctl_emulation import IoctlModule
from test_soc_fan_emulation import MEM, MASK, arm


class OpenModule(IoctlModule):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c = (self.x(i) for i in range(3))
        result = 0
        if name in ("_dev_info", "_dev_err", "_printk", "mutex_lock", "mutex_unlock",
                    "_raw_spin_lock_irq", "_raw_spin_unlock_irq"):
            pass
        elif name == "__kmalloc_noprof":
            self.alloc_index += 1
            self.events.append(("alloc", a))
            if self.alloc_index != self.fail_at:
                result = MEM + 0x7000 + self.alloc_index * 0x1000
                self.allocs[result] = self.alloc_index
        elif name == "kfree":
            if a:
                if a == MEM + 0x4000:
                    self.events.append(("free", "data"))
                else:
                    self.events.append(("free", self.allocs.pop(a)))
        elif name == "nonseekable_open":
            result = 0
        else:
            return super().service(uc, pc, size, ctx)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def scenario_open(self, case):
        self.case, self.events = case, []
        self.allocs, self.alloc_index, self.fail_at = {}, 0, case["fail_at"]
        self.now, self.gpios = 100000000, {}
        self.put(MEM, bytes(0x10000))
        self.u32(self.symbols["bufsiz"], 32)
        head = self.symbols["device_list"]
        inode, filp, data, spi = (MEM + x for x in (0x2000, 0x3000, 0x4000, 0x5000))
        entry = data + 0x18
        self.u64(head, head if case["empty"] else entry)
        self.u64(head + 8, head if case["empty"] else entry)
        self.u64(entry, head)
        self.u64(entry + 8, head)
        self.u32(data, 0x12345678)
        self.u64(data + 8, spi)
        self.u32(data + 0x7c, 1)
        self.u32(spi + 0x398, 2000000)
        self.u32(inode + 0x4c, 0x12345678 if case["match"] else 0x12345679)
        results = []
        ret = self.invoke("st54spi_open", inode, filp) & 0xffffffff
        results.append(("open", ret, bool(self.read(filp + 0x20, 8))))
        if not ret:
            if case["busy"]:
                other = filp + 0x100
                ret2 = self.invoke("st54spi_open", inode, other) & 0xffffffff
                results.append(("second_open", ret2, bool(self.read(other + 0x20, 8))))
            if case["removed"]:
                self.u64(data + 8, 0)
                self.u64(data + 16, 0)
            ret = self.invoke("st54spi_release", inode, filp) & 0xffffffff
            results.append(("release", ret, bool(self.read(filp + 0x20, 8))))
        state = tuple(self.read(data + off, size) for off, size in
                      ((0x58, 4), (0x88, 4), (0x8c, 4), (0x90, 4), (0x94, 4)))
        buffers = tuple(bool(self.read(data + off, 8)) for off in (0x60, 0x68, 0x70))
        return results, state, buffers, self.events, sorted(self.allocs.values())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    stock, candidate = OpenModule(args.stock), OpenModule(args.candidate)
    cases, cleanup_differences = 0, 0
    for empty, match, fail_at, busy, removed in itertools.product(
            (False, True), (False, True), (0, 1, 2, 3), (False, True), (False, True)):
        case = dict(empty=empty, match=match, fail_at=fail_at, busy=busy, removed=removed)
        left, right = stock.scenario_open(case), candidate.scenario_open(case)
        if removed and not empty and match and not fail_at:
            # The candidate frees detached state on last close. The stock release
            # leaves it allocated in this simulated removal path.
            assert left[:3] == right[:3], (case, left, right)
            assert left[3] == [("alloc", 32)] * 3 and left[4] == [1, 2, 3]
            assert right[3] == [("alloc", 32)] * 3 + [("free", n) for n in (1, 2, 3)] + [("free", "data")]
            assert right[4] == []
            cleanup_differences += 1
        else:
            assert left == right, (case, left, right)
        expected = -6 if empty or not match else -12 if fail_at else 0
        assert left[0][0][1] == (expected & 0xffffffff), (case, left)
        if not expected and busy:
            assert left[0][1][1] == (-16 & 0xffffffff)
        cases += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          cases=cases, unexpected_differences=0, intentional_cleanup_differences=cleanup_differences,
                          limitations=["Device list, allocation and locks are mocked",
                                       "Removal is represented by clearing pointers",
                                       "Real concurrency and GPIOs are untested"]), indent=2))


if __name__ == "__main__":
    main()
