#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare resume with nonzero shared gesture flags and completion state."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_power import Power, arm


class SharedPower(Power):
    extra_data = ("ufp_tp_ops",)

    def service(self, uc, pc, size, context):
        name = self.stubs.get(pc)
        if name == "wait_for_completion_timeout":
            addr = uc.reg_read(arm.UC_ARM64_REG_X0)
            assert addr == self.symbols["ufp_tp_ops"] + 0x80
            super().service(uc, pc, size, context)
            self.calls[-1] = (name, "gesture_complete", self.calls[-1][2])
        else:
            super().service(uc, pc, size, context)

    def run_shared(self, flags, **kwargs):
        ops = self.symbols["ufp_tp_ops"]
        self.uc.mem_write(ops, bytes(0xa8))
        self.uc.mem_write(ops + 0x80, struct.pack("<I", 2))
        self.uc.mem_write(ops + 0xa0, bytes(flags))
        result = self.run("syna_dev_resume", **kwargs)
        return result, bytes(self.uc.mem_read(ops + 0x80, 4)), bytes(self.uc.mem_read(ops + 0xa0, 3))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--report-only", action="store_true")
    args = p.parse_args()
    old, new = (SharedPower(path) for path in (args.stock, args.candidate))
    cases = differences = waits = 0
    examples = []
    for flags, state, low, callback in itertools.product(
            ((0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 1), (2, 0, 1)),
            (1, 2), (0, 1), (0, 1)):
        kwargs = dict(state=state, low=low, callback=callback)
        x, y = old.run_shared(flags, **kwargs), new.run_shared(flags, **kwargs)
        waits += any(e[0] == "wait_for_completion_timeout" for e in x[0][1])
        if x != y:
            differences += 1
            if len(examples) < 4:
                examples.append(dict(flags=flags, **kwargs, stock_calls=x[0][1], candidate_calls=y[0][1],
                                     stock_flags=x[2].hex(), candidate_flags=y[2].hex()))
        cases += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          cases=cases, case_count=cases, passed=cases-differences, match=differences == 0, differences=differences, waits=waits, examples=examples,
                          device_access=False, limitations=["Controller operations and completion are modeled."]),
                     indent=2))
    if differences and not args.report_only:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
