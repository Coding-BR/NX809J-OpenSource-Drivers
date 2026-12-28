#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare USBSS probe initialization up to SDAM registration."""
import argparse
from itertools import product
import json
from pathlib import Path

from unicorn import arm64_const as arm
from test_soc_fan_emulation import Module, MEM, STACK, STOP, MASK


class ProbePrefix(Module):
    def stop(self, uc, pc, size, ctx):
        self.stopped = True
        uc.emu_stop()

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name == "devm_nvmem_cell_get":
            self.stop(uc, pc, size, ctx)
            return
        if name == "devm_kmalloc":
            self.put(MEM + 0x1000, bytes(0x800))
            result = MEM + 0x1000
        elif name == "__devm_regmap_init":
            result = MEM + 0x7000
        elif name == "devm_pinctrl_get":
            result = MEM + 0x5000 if self.pins else MASK - 18
            self.events.append(("pinctrl_get",))
        elif name == "pinctrl_lookup_state":
            assert self.string(b) == b"active"
            result = MEM + 0x5100
            self.events.append(("pinctrl_lookup",))
        elif name == "pinctrl_select_state":
            self.events.append(("pinctrl_select",))
        elif name == "of_find_property":
            assert self.string(b) == b"wcd-usb-sbu-compliance"
            result = int(self.compliance)
        elif name == "regmap_update_bits_base":
            assert a == MEM + 0x7000
            self.events.append(("update", b & 0xffffffff, c & 0xffffffff, d & 0xffffffff))
        elif name == "regmap_write":
            assert a == MEM + 0x7000
            self.events.append(("write", b & 0xffffffff, c & 0xffffffff))
        elif name == "regmap_read":
            assert a == MEM + 0x7000
            self.events.append(("read", b & 0xffffffff))
            self.u32(c, self.version)
        elif name in ("__pm_runtime_resume", "devm_regulator_bulk_get", "regulator_bulk_enable"):
            self.events.append((name,))
        elif name in ("__mutex_init", "mutex_lock", "mutex_unlock", "pm_stay_awake", "pm_relax",
                      "pm_runtime_enable", "__pm_runtime_use_autosuspend",
                      "pm_runtime_set_autosuspend_delay", "device_set_wakeup_capable",
                      "device_wakeup_enable", "_printk", "_dev_err", "_dev_info",
                      "devm_regmap_qti_debugfs_register"):
            pass
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def run(self, compliance, version, pins):
        self.events, self.stopped = [], False
        self.compliance, self.version, self.pins = compliance, version, pins
        self.put(MEM + 0x3000, bytes(0x500))
        self.u64(self.symbols["wcd_usbss_ctxt_"], 0)
        self.uc.reg_write(arm.UC_ARM64_REG_X0, MEM + 0x3000)
        self.uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        self.uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
        self.uc.emu_start(self.symbols["wcd_usbss_probe"], STOP, count=30000)
        assert self.stopped, "probe did not reach SDAM registration"
        p = MEM + 0x1000
        return (list(self.events), self.read(p + 0x1f8, 4), self.read(p + 0x218, 1),
                self.read(p + 0x1fc, 4))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = ProbePrefix(args.stock), ProbePrefix(args.candidate)
    count = 0
    for case in product(range(2), (0, 1, 2), range(2)):
        a, b = stock.run(*case), candidate.run(*case)
        if a != b:
            raise AssertionError(f"{case}: {a} != {b}")
        count += 1
    print(json.dumps({"cases": count, "match": True,
                      "scope": "probe through register initialization, before SDAM registration"}, indent=2))


if __name__ == "__main__":
    main()
