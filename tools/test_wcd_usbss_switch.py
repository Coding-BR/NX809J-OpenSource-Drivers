#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare USBSS switch transitions against stock using a simulated regmap."""
import argparse
from itertools import product
import json
from pathlib import Path

from unicorn import arm64_const as arm
from test_soc_fan_emulation import Module, MEM, MASK


class Switch(Module):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d, e, f, g = (self.x(i) for i in range(7))
        result = 0
        if name == "regmap_update_bits_base":
            assert a == MEM + 0x7000
            reg, mask, val = b & 0xffffffff, c & 0xffffffff, d & 0xffffffff
            self.events.append(("update", reg, mask, val, e, f & 0xffffffff, g & 0xffffffff))
            self.regs[reg] = (self.regs.get(reg, 0) & ~mask) | (val & mask)
        elif name in ("regmap_write", "regmap_read"):
            assert a == MEM + 0x7000
            reg = b & 0xffffffff
            if name == "regmap_read":
                self.u32(c, self.regs.get(reg, 0))
                self.events.append(("read", reg))
            else:
                self.regs[reg] = c & 0xffffffff
                self.events.append(("write", reg, c & 0xffffffff))
        elif name in ("mutex_lock", "mutex_unlock"):
            self.events.append((name, a - (MEM + 0x1000)))
        elif name in ("pm_stay_awake", "pm_relax", "__pm_runtime_idle", "__pm_runtime_suspend"):
            self.events.append((name,))
        elif name == "ktime_get_mono_fast_ns":
            result = 123456789
        elif name == "__pm_runtime_resume":
            self.events.append((name, b & 0xffffffff))
            result = self.pm_result
        elif name in ("usleep_range_state", "msleep", "msleep_interruptible"):
            self.events.append((name, a, b if name == "usleep_range_state" else 0))
        elif name in ("_printk", "_dev_err", "_dev_info", "cancel_delayed_work_sync",
                      "queue_delayed_work_on"):
            if name in ("cancel_delayed_work_sync", "queue_delayed_work_on"):
                self.events.append((name,))
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def run(self, cable, connected, initial, compliance, standby, version, pm_result, usage):
        self.events, self.regs = [], {}
        self.pm_result = pm_result
        p = MEM + 0x1000
        self.put(p, bytes(0x400))
        self.u64(self.symbols["wcd_usbss_ctxt_"], p)
        self.u64(p, MEM + 0x7000)
        self.u64(p + 8, MEM + 0x6000)
        self.put(MEM + 0x6000, bytes(0x300))
        self.u32(MEM + 0x6000 + 0x1e0, usage)
        self.u32(p + 0x170, initial)
        self.byte(p + 0x190, standby)
        self.byte(p + 0x191, standby)
        self.u32(p + 0x1f8, version)
        self.byte(p + 0x218, compliance)
        result = self.invoke("wcd_usbss_switch_update", cable, connected) & 0xffffffff
        return (result, bytes(self.uc.mem_read(p + 0x170, 0x48)).hex(),
                list(self.events), dict(self.regs), self.read(MEM + 0x6000 + 0x1e0, 4))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock = Switch(args.stock, large_sections=True)
    candidate = Switch(args.candidate, large_sections=True)
    count = 0
    for case in product(range(9), range(2), (0, 1, 8, 32, 255), range(2),
                        range(2), range(2), (0, 1, -5, -13), (0, 3)):
        a, b = stock.run(*case), candidate.run(*case)
        if a != b:
            for i, (left, right) in enumerate(zip(a, b)):
                if left != right:
                    if i == 2:
                        pos = next((j for j, pair in enumerate(zip(left, right))
                                    if pair[0] != pair[1]), min(len(left), len(right)))
                        raise AssertionError(f"{case} events at {pos}: {left[pos:pos+5]} != {right[pos:pos+5]}")
                    raise AssertionError(f"{case} field {i}: {left} != {right}")
        count += 1
    print(json.dumps({"cases": count, "match": True,
                      "scope": "ARM64 with simulated regmap and runtime PM"}, indent=2))


if __name__ == "__main__":
    main()
