#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare USBSS probe paths with simulated kernel services; never accesses a device."""
import argparse
from collections import Counter
import json
from itertools import product
from pathlib import Path

from unicorn import arm64_const as arm, UcError, UC_HOOK_MEM_INVALID
from test_soc_fan_emulation import MEM, STACK, STOP, MASK
from test_wcd_usbss_probe_prefix import ProbePrefix


class ProbeLifecycle(ProbePrefix):
    def __init__(self, path):
        super().__init__(path)
        self.uc.hook_add(UC_HOOK_MEM_INVALID, self.invalid_memory)

    def invalid_memory(self, uc, access, address, size, value, ctx):
        self.fault = (access, address if address < 0x10000 else "unmapped", size)
        return False

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name == "devm_kmalloc" and self.failure == "alloc":
            result = 0
        elif name == "__devm_regmap_init" and self.failure == "regmap":
            result = 0
        elif name == "regulator_bulk_disable":
            self.events.append((name,))
        elif name == "devm_nvmem_cell_get":
            assert self.string(b) == b"usb_mode"
            self.events.append((name, self.failure == "nvmem"))
            result = MASK - 516 if self.failure == "nvmem" else MEM + 0x7200
        elif name == "devm_request_threaded_irq":
            self.events.append((name, b & 0xffffffff, c == 0, self.string(self.x(5)).decode()))
            result = -22 if self.failure == "irq" else 0
        elif name == "irq_set_irq_wake":
            self.events.append((name, a & 0xffffffff, b & 0xffffffff))
        elif name == "ktime_get_mono_fast_ns":
            result = 100000000000
        elif name == "__dev_fwnode":
            result = MEM + 0x7600
        elif name == "typec_mux_register":
            self.events.append((name,))
            result = MASK - 21 if self.failure == "mux" else MEM + 0x7300
        elif name == "dev_err_probe":
            self.events.append((name, b & 0xffffffff))
            result = b
        elif name == "kobject_create_and_add":
            self.events.append((name, self.string(a).decode()))
            result = 0 if self.failure == "kobject" else MEM + 0x7400
        elif name in ("sysfs_create_file", "sysfs_create_file_ns"):
            self.sysfs_count += 1
            self.events.append((name, self.sysfs_count))
            result = -22 if self.failure == "sysfs" and self.sysfs_count == 1 else 0
        elif name == "kthread_create_on_node":
            self.events.append((name,))
            result = MEM + 0x7500
        elif name in ("wake_up_process", "pm_runtime_mark_last_busy", "__pm_runtime_suspend",
                      "pm_runtime_dont_use_autosuspend", "__pm_runtime_disable", "__init_rwsem", "usleep_range_state", "device_wakeup_disable", "device_set_wakeup_capable"):
            self.events.append((name,))
        elif name == "__pm_runtime_resume":
            self.events.append((name, b & 0xffffffff))
            result = -13 if self.failure == "runtime" else 0
        elif name == "devm_regulator_bulk_get":
            self.events.append((name,))
            result = -22 if self.failure == "supplies" else 0
        elif name == "regulator_bulk_enable":
            self.events.append((name,))
            result = -22 if self.failure == "enable" else 0
        elif name == "__devm_add_action":
            self.events.append((name,))
        else:
            super().service(uc, pc, size, ctx)
            return
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def run(self, compliance, version, pins, failure):
        self.events, self.stopped, self.sysfs_count, self.fault = [], False, 0, None
        self.compliance, self.version, self.pins, self.failure = compliance, version, pins, failure
        self.put(MEM + 0x1000, bytes(0x800))
        self.put(MEM + 0x3000, bytes(0x500))
        self.u64(self.symbols["wcd_usbss_ctxt_"], 0)
        self.uc.reg_write(arm.UC_ARM64_REG_X0, MEM + 0x3000)
        self.uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        self.uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
        try:
            self.uc.emu_start(self.symbols["wcd_usbss_probe"], STOP, count=100000)
        except UcError:
            if self.fault is None:
                raise
        if self.fault:
            return ("fault", self.fault, list(self.events))
        assert self.uc.reg_read(arm.UC_ARM64_REG_PC) == STOP, "probe did not return"
        return ("return", self.x(0) & 0xffffffff, list(self.events),
                self.read(MEM + 0x1000 + 0x1f8, 4),
                self.read(MEM + 0x1000 + 0x218, 1),
                self.read(MEM + 0x1000 + 0x1fc, 4))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = ProbeLifecycle(args.stock), ProbeLifecycle(args.candidate)
    count, matches = 0, 0
    faults = {"stock": Counter(), "candidate": Counter()}
    differences, returned = Counter(), Counter()
    failures = ("none", "alloc", "runtime", "supplies", "enable", "regmap",
                "nvmem", "irq", "mux", "kobject", "sysfs")
    for case in product(range(2), (0, 1, 2), range(2), failures):
        a, b = stock.run(*case), candidate.run(*case)
        failure = case[-1]
        for label, outcome in (("stock", a), ("candidate", b)):
            if outcome[0] == "fault":
                faults[label][failure] += 1
        assert b[0] == "return", (case, b)
        expected = {"alloc": -12, "runtime": -13, "supplies": -22,
                    "enable": -22, "regmap": -22, "mux": -22}.get(failure, 0)
        assert b[1] == expected & 0xffffffff, (case, b)
        if failure in ("regmap", "mux"):
            assert ("regulator_bulk_disable",) in b[2], (case, b)
        if failure in ("runtime", "supplies", "enable"):
            assert ("regulator_bulk_disable",) not in b[2], (case, b)
        returned[failure] += 1
        if a == b:
            matches += 1
        else:
            differences[failure] += 1
        count += 1
    print(json.dumps({"cases": count, "matching_outcomes": matches,
                      "candidate_expected_returns": dict(returned),
                      "emulated_memory_faults": {k: dict(v) for k, v in faults.items()},
                      "differing_outcomes_by_injection": dict(differences),
                      "scope": "Mocked probe services and failure returns; a memory fault is not a successful probe. Candidate cleanup intentionally differs."}, indent=2))



if __name__ == "__main__":
    main()
