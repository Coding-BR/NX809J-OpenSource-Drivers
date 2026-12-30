#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare IMEM proc registration and cleanup with modeled procfs services."""
import argparse
import hashlib
import json
from pathlib import Path

from unicorn import arm64_const as arm
from test_soc_fan_emulation import Module, MASK, MEM


class Lifecycle(Module):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name == "proc_mkdir":
            self.events.append((name, self.string(a).decode(), bool(b)))
            result = 0 if self.failure == -1 else MEM + 0x1000
        elif name == "proc_create":
            ops = next((key for key in ("ddr_id_proc_fops", "board_id_proc_fops")
                        if self.symbols[key] == d), None)
            assert ops is not None
            self.events.append((name, self.string(a).decode(), b & 0xffffffff, bool(c), ops))
            result = 0 if self.failure == self.created else MEM + 0x1100 + self.created * 16
            self.created += 1
        elif name == "remove_proc_entry":
            self.events.append((name, self.string(a).decode(), bool(b)))
        elif name == "_printk":
            pass
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def run(self, failure, cleanup=False):
        self.failure, self.created, self.events = failure, 0, []
        result = self.invoke("init_module") & 0xffffffff
        if result & 0x80000000:
            result -= 1 << 32
        init_events = self.events[:]
        self.events = []
        if cleanup:
            self.invoke("cleanup_module")
        return result, init_events, self.events[:]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "output"):
        parser.add_argument("--" + name, type=Path, required=name != "output")
    args = parser.parse_args()
    stock, candidate = Lifecycle(args.stock), Lifecycle(args.candidate)
    cases = []
    for failure in (None, -1, 0, 1, 2, 3):
        left, right = stock.run(failure), candidate.run(failure, cleanup=True)
        # Both implementations should make the same registration and rollback calls.
        # The candidate reports failures and supports unloading, unlike the stock module.
        assert left[1] == right[1], (failure, left, right)
        assert left[0] == 0, (failure, left)
        assert right[0] == (0 if failure is None else -5), (failure, right)
        expected_cleanup = []
        if failure is None:
            expected_cleanup = [
                ("remove_proc_entry", name, False) for name in
                ("driver/board_id", "driver/ddr_id", "vendor_imem/board_id",
                 "vendor_imem/ddr_id", "vendor_imem")]
        assert right[2] == expected_cleanup, (failure, right)
        cases.append({"failure": "none" if failure is None else
                      "mkdir" if failure == -1 else f"create_{failure}",
                      "stock_init_return": left[0], "candidate_init_return": right[0],
                      "init_events": left[1], "candidate_exit_events": right[2]})
    report = {
        "stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
        "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
        "cases": cases,
        "stock_has_cleanup_module": "cleanup_module" in stock.symbols,
        "scope": "Modeled procfs registration, rollback and candidate unload. Candidate returns -EIO on failure and provides unload cleanup. No device test."
    }
    assert not report["stock_has_cleanup_module"]
    output = json.dumps(report, indent=2) + "\n"
    if args.output:
        args.output.write_text(output)
    print(output, end="")


if __name__ == "__main__":
    main()
