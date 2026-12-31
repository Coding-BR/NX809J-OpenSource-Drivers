#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Exercise the periodic pump callback with synchronous self-wait detection."""
import argparse
import hashlib
import json
from itertools import product
from pathlib import Path

from test_awp1921_emulation import PumpModule, MEM


class SelfWait(Exception):
    pass


class WorkerModule(PumpModule):
    strict = False
    in_worker = False

    def service(self, uc, pc, size, ctx):
        if (self.strict and self.in_worker
                and self.names[pc] == "cancel_delayed_work_sync"
                and self.x(0) == MEM + 0x2830):
            raise SelfWait("callback synchronously waits for its own work")
        return super().service(uc, pc, size, ctx)

    def run_case(self, case, strict):
        self.strict = strict
        self.in_worker = case["op"] == "check"
        try:
            return self.scenario(case)
        finally:
            self.in_worker = False


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = WorkerModule(args.stock), WorkerModule(args.candidate)
    checks = controls = self_waits = 0
    for status, gpio, enabled, failures in product(
            (0, 0x20), (-1, 12), (0, 1), ((), (-5,), (-5,) * 6)):
        case = dict(op="check", status=status, gpio=gpio, enabled=enabled,
                    speed=3, freq=0x1234, failures=failures)
        baseline = stock.run_case(case, False)
        try:
            stock.run_case(case, True)
        except SelfWait:
            self_waits += 1
        actual = candidate.run_case(case, True)
        assert not any(e[0] == "cancel_delayed_work_sync" for e in actual[1]), case
        expected = (baseline[0], [e for e in baseline[1]
                                  if e[0] != "cancel_delayed_work_sync"], *baseline[2:])
        assert actual == expected, (case, expected, actual)
        checks += 1
    assert self_waits > 0
    for gpio, enabled, on in product((-1, 12), (0, 1), (0, 1)):
        case = dict(op="enable", status=0x20, gpio=gpio, enabled=enabled,
                    speed=3, freq=0x1234, failures=(), on=on)
        baseline = stock.run_case(case, True)
        actual = candidate.run_case(case, True)
        assert actual == baseline, (case, baseline, actual)
        if gpio >= 0:
            assert any(e[0] == "cancel_delayed_work_sync" for e in actual[1]), case
        controls += 1
    print(json.dumps({
        "stock_sha256": digest(args.stock),
        "candidate_sha256": digest(args.candidate),
        "callback_cases": checks,
        "external_control_cases": controls,
        "stock_self_wait_cases": self_waits,
        "candidate_self_wait_cases": 0,
        "scope": "ARM64 emulation with mocked kernel services, no real workqueue or hardware",
        "comparison": "callback effects compared after removing synchronous cancellation events",
    }, indent=2))


if __name__ == "__main__":
    main()
