#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare USBSS bias, SDAM and sleep transitions with simulated kernel services."""
import argparse
from itertools import product
import json
from pathlib import Path

from unicorn import arm64_const as arm
from test_soc_fan_emulation import Module, MEM, MASK


class Sequences(Module):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        args = [self.x(i) for i in range(7)]
        result = 0
        if name == "regmap_update_bits_base":
            assert args[0] == MEM + 0x7000
            self.events.append(("update_bits", *[x & 0xffffffff for x in args[1:4]],
                                args[4], args[5] & 0xffffffff, args[6] & 0xffffffff))
            result = self.error
        elif name in ("regmap_write", "regmap_read"):
            assert args[0] == MEM + 0x7000
            self.events.append((name, args[1] & 0xffffffff,
                                args[2] & 0xffffffff if name == "regmap_write" else None))
            if name == "regmap_read":
                self.u32(args[2], 0)
            result = self.error
        elif name in ("usleep_range_state", "msleep"):
            self.events.append((name, *(args[:2] if name == "usleep_range_state" else args[:1])))
        elif name in ("mutex_lock", "mutex_unlock"):
            self.events.append((name, args[0] - (MEM + 0x1000)))
        elif name == "typec_mux_get_drvdata":
            result = MEM + 0x1000 if self.present else 0
        elif name == "pm_stay_awake":
            self.events.append((name, args[0]))
        elif name == "queue_work_on":
            self.events.append((name, args[0] & 0xffffffff, args[1], args[2] - (MEM + 0x1000)))
        elif name in ("_printk", "_dev_err", "_dev_info"):
            pass
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def run(self, operation, state, compliance, present, suspended, deferred, error):
        self.events = []
        self.error = error
        self.present = present
        p = MEM + 0x1000
        self.put(p, bytes(0x400))
        self.u64(self.symbols["wcd_usbss_ctxt_"], p if present else 0)
        self.u64(p, MEM + 0x7000)
        self.u64(p + 8, MEM + 0x6000)
        self.byte(p + 0x218, compliance)
        self.byte(p + 0x210, suspended)
        self.byte(p + 0x211, deferred)
        self.u32(p + 0x214, state)
        self.u32(p + 0x1fc, 2)
        if operation == "mux":
            self.u32(p + 0x20, state)
            self.u64(MEM + 0x3008, state)
            if error:
                self.u64(p + 8, 0)
            workqueue = self.externals["system_freezable_wq"]
            self.u64(workqueue, MEM + 0x8000)
            result = self.invoke("wcd_usbss_mux_set", 0, MEM + 0x3000)
        elif operation == "pd":
            if not present:
                return None
            result = self.invoke("wcd_usbss_pd_pu_enable")
        elif operation == "sdam":
            if not present:
                return None
            result = self.invoke("wcd_usbss_sdam_handle_events_locked", state)
        elif operation == "resume":
            result = self.invoke("wcd_usbss_pm_resume", 0)
        else:
            result = self.invoke("wcd_usbss_pm_suspend", 0)
        return (result & 0xffffffff, bytes(self.uc.mem_read(p + 0x1fc, 0x1c)).hex(),
                list(self.events))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock = Sequences(args.stock, large_sections=True)
    candidate = Sequences(args.candidate, large_sections=True)
    counts = {}
    for op in ("pd", "sdam", "resume", "suspend", "mux"):
        count = 0
        for state, compliance, present, suspended, deferred, error in product(
                range(10), range(2), range(2), range(2), range(2), (0, -5)):
            if not present and op in ("pd", "sdam"):
                continue
            case = op, state, compliance, present, suspended, deferred, error
            a, b = stock.run(*case), candidate.run(*case)
            if a != b:
                raise AssertionError(f"{case}: stock {a} != candidate {b}")
            count += 1
        counts[op] = count
    print(json.dumps({"cases": counts, "match": True,
                      "scope": "ARM64 with mocked regmap, delay and mutex services"}, indent=2))


if __name__ == "__main__":
    main()
