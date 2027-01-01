#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare touchscreen interrupt handling with modeled kernel services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from unicorn import arm64_const as arm
from test_zte_tpd_gestures import Touch, DEVICE, STACK, STOP
from test_zte_tpd_dev_probe import put, redirect_local_calls, signed32

HW, TASK, DESC, TCM_DEV = (0xb00000 + n * 0x10000 for n in range(4))


class Interrupt(Touch):
    functions = ("syna_dev_isr",)
    services = dict.fromkeys(("_printk", "__stack_chk_fail", "wait_for_completion_timeout",
                              "gpio_to_desc", "gpiod_get_raw_value", "syna_tcm_get_event_data"), 0)
    extra_sections = ((".rodata", 0x1000000), (".codetag.alloc_tags", 0x2000000))

    def __init__(self, path):
        super().__init__(path)
        redirect_local_calls(self, path)
        self.uc.mem_map(HW, 0x40000)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, TASK)
        put(self.uc, TASK + 0x710, "<Q", 0x12345678)

    def service(self, uc, pc, size, context):
        name = self.stubs[pc]
        a, b, c = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
        result = 0
        if name == "__stack_chk_fail":
            raise ValueError("Stack check failed")
        if name == "_printk":
            self.calls.append((name,))  # Log strings are excluded.
        elif name == "wait_for_completion_timeout":
            self.calls.append((name, a - DEVICE, b & 0xffffffff))
            result = self.wait
        elif name == "gpio_to_desc":
            self.calls.append((name, signed32(a)))
            result = DESC
        elif name == "gpiod_get_raw_value":
            self.calls.append((name, a))
            result = self.gpio
        elif name == "syna_tcm_get_event_data":
            self.calls.append((name, a, c - DEVICE))
            put(uc, b, "<B", 7)
            put(uc, c, "<I", 0x1234)
            result = self.event_result
        else:
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run_case(self, bypass, enabled, wait, gpio, active, event_result, pid):
        uc = self.uc
        self.calls = []
        self.wait, self.gpio, self.event_result = wait, gpio, event_result
        uc.mem_write(DEVICE, bytes(8192))
        put(uc, DEVICE, "<Q", TCM_DEV)
        put(uc, DEVICE + 0x270, "<Q", HW)
        put(uc, DEVICE + 0x578, "<B", bypass)
        put(uc, DEVICE + 0x57c, "<I", enabled)
        put(uc, HW + 0xa8, "<ii", 17, active)
        put(uc, TASK + 0x708, "<I", pid)
        for reg, val in ((arm.UC_ARM64_REG_X0, 17), (arm.UC_ARM64_REG_X1, DEVICE),
                         (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.fn["syna_dev_isr"][0], STOP, count=10000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Interrupt handler did not return")
        return (signed32(uc.reg_read(arm.UC_ARM64_REG_X0)), self.calls.copy(),
                bytes(uc.mem_read(DEVICE, 8192)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = (Interrupt(path) for path in (a.stock, a.candidate))
    count, failures = 0, []
    for case in itertools.product((0, 1, 2), (0, 1, 2), (0, 1), (-1, 0, 1),
                                  (0, 1, 2), (-5, 0, 1), (1, 1234)):
        old, new = (m.run_case(*case) for m in (stock, candidate))
        count += 1
        if old != new:
            failures.append({"case": case, "stock_return": old[0], "candidate_return": new[0],
                             "stock_calls": old[1], "candidate_calls": new[1],
                             "state_equal": old[2] == new[2]})
    sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    print(json.dumps({"stock_sha256": sha(a.stock), "candidate_sha256": sha(a.candidate),
                      "case_count": count, "passed": count - len(failures),
                      "match": not failures, "device_access": False, "failures": failures}, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
