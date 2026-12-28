#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare one USBSS surge-monitor iteration with simulated registers."""
import argparse
from itertools import product
import json
from pathlib import Path

from unicorn import arm64_const as arm
from test_soc_fan_emulation import Module, MEM, MASK


class Surge(Module):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name == "kthread_should_stop":
            result = int(self.iterations > 0)
            self.iterations += 1
        elif name == "ktime_get_mono_fast_ns":
            result = 123456789
        elif name == "__pm_runtime_resume":
            self.events.append((name, b & 0xffffffff))
            result = self.pm_result
        elif name in ("pm_stay_awake", "pm_relax", "__pm_runtime_idle", "__pm_runtime_suspend"):
            self.events.append((name,))
        elif name in ("mutex_lock", "mutex_unlock"):
            self.events.append((name, a - (MEM + 0x1000)))
        elif name == "regmap_read":
            assert a == MEM + 0x7000
            reg = b & 0xffffffff
            self.events.append(("read", reg))
            val = self.values.get(reg, 0)
            if self.fail_read == len([e for e in self.events if e[0] == "read"]):
                result = -5
            else:
                self.u32(c, val)
        elif name == "regmap_update_bits_base":
            assert a == MEM + 0x7000
            reg, mask, val = b & 0xffffffff, c & 0xffffffff, d & 0xffffffff
            self.events.append(("update", reg, mask, val))
        elif name in ("regcache_mark_dirty", "regcache_sync"):
            self.events.append((name,))
        elif name == "blocking_notifier_call_chain":
            self.events.append((name, b & 0xffffffff, bool(c)))
        elif name == "msleep_interruptible":
            self.events.append((name, a & 0xffffffff))
        elif name in ("_printk", "_dev_err", "_dev_info"):
            pass
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def run(self, enable, cable, suspended, standby, values, fail_read, pm_result):
        self.events, self.iterations = [], 0
        self.values, self.fail_read, self.pm_result = values, fail_read, pm_result
        p = MEM + 0x1000
        self.put(p, bytes(0x400))
        self.put(MEM + 0x6000, bytes(0x300))
        self.u64(self.symbols["wcd_usbss_ctxt_"], p)
        self.u64(p, MEM + 0x7000)
        self.u64(p + 8, MEM + 0x6000)
        self.u32(p + 0x170, cable)
        self.byte(p + 0x174, enable)
        self.u32(p + 0x188, 15000)
        self.byte(p + 0x191, standby)
        self.byte(p + 0x210, suspended)
        rc = self.invoke("wcd_usbss_surge_kthread_fn", 0) & 0xffffffff
        return rc, list(self.events), self.read(p + 0x200, 4)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    stock, candidate = Surge(args.stock, True), Surge(args.candidate, True)
    # Values exercise early failure, repeated RCO reads and the final toggle check.
    values = ({}, {0xa1: 0xff, 0x06: 0}, {0xa1: 0xff, 0x06: 1},
              {0xa1: 0xff, 0x15: 2, 0x06: 1})
    count = 0
    for case in product(range(2), (0, 1, 8, 32), range(2), range(2), values,
                        (0, 1, 2, 3, 12), (0, -5)):
        a, b = stock.run(*case), candidate.run(*case)
        if a != b:
            raise AssertionError(f"{case}: {a} != {b}")
        count += 1
    print(json.dumps({"cases": count, "match": True,
                      "scope": "one thread iteration with mocked registers and services"}, indent=2))


if __name__ == "__main__":
    main()
