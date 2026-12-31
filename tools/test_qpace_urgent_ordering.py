#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare urgent QPaCE transactions with simulated MMIO and CPU migration."""
import argparse
from itertools import product
import json
from pathlib import Path

from unicorn import arm64_const as arm
from test_qpace_offline import Qpace
from test_soc_fan_emulation import MEM


class UrgentTrace(Qpace):
    def mmio_write(self, uc, access, addr, size, value, ctx):
        self.trace.append(("write", addr - MEM, size, value))
        if size == 4 and (addr - MEM) % 4096 == 0:
            self.pending = self.retry_pending
        super().mmio_write(uc, access, addr, size, value, ctx)

    def status_read(self, uc, access, addr, size, value, ctx):
        super().status_read(uc, access, addr, size, value, ctx)
        if (addr - MEM - 0xc000) % 4096 == 0x18:
            self.trace.append(("read", addr - MEM, size, self.read(addr, size)))

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        if name == "preempt_schedule":
            self.trace.append(("preempt_schedule",))
            if self.migrate_to is not None:
                self.u32(MEM + 0x30000 + 0x28, self.migrate_to)
                self.migrate_to = None
        elif name == "_printk":
            self.trace.append(("error", self.string(self.x(0)).decode(),
                               self.string(self.x(1)).decode(),
                               self.x(2) & 0xffffffff, self.x(3) & 0xffffffff))
        super().service(uc, pc, size, ctx)

    def transaction(self, operation, cpu, migrate_to, status, retry_status,
                    initial_pending, retry_pending, src, dst, input_size):
        self.setup(0, 0, 1)
        task = MEM + 0x30000
        self.put(task, bytes(0x100))
        self.u32(task + 0x28, cpu)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, task)
        self.trace = []
        self.migrate_to = migrate_to
        self.retry_triggered = False
        self.status = (status << 20) | 0x12345
        self.retry_status = (retry_status << 20) | 0x54321
        self.pending = initial_pending
        self.retry_pending = retry_pending
        args = (src, dst) if operation == "compress" else (src, dst, input_size)
        ret = self.invoke("qpace_urgent_" + operation, *args) & 0xffffffff
        return (ret, self.read(task + 0x10, 4), self.read(task + 0x28, 4),
                self.trace)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = UrgentTrace(args.stock), UrgentTrace(args.candidate)
    cases = 0
    for case in product(
        ("compress", "decompress"), (0, 7), (None, 0, 7),
        (0, 1, 14), (0, 3), (0, 2), (0, 2),
        ((0, 0x100), (0x123456789abc, 0x987654321000),
         (0xffffffffffffffff, 0x123456789abc)),
        (0, 4096),
    ):
        operation, cpu, migrate, status, retry, pending, retry_pending, addresses, size = case
        inputs = (operation, cpu, migrate, status, retry, pending, retry_pending,
                  *addresses, size)
        a, b = stock.transaction(*inputs), candidate.transaction(*inputs)
        if a != b:
            raise AssertionError(f"Transaction mismatch {inputs}: {a!r} != {b!r}")
        cases += 1
    print(json.dumps({
        "match": True, "cases": cases,
        "scope": "synthetic ordered MMIO reads and writes, preemption, CPU migration, "
                 "error arguments, return values and preemption count",
        "limits": "Does not model memory barriers, actual DMA, interrupt timing or hardware",
    }, indent=2))


if __name__ == "__main__":
    main()
