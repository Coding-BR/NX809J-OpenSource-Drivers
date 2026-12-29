#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare KMParam boot modes and exported flags with modeled printk/strncmp."""
import argparse
import hashlib
import json
from pathlib import Path

from unicorn import arm64_const as arm
from test_soc_fan_emulation import Module, MEM, MASK


class Kmparam(Module):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c = (self.x(i) for i in range(3))
        result = 0
        if name == "strncmp":
            left, right = self.string(a)[:c], self.string(b)[:c]
            result = (left > right) - (left < right)
        elif name == "_printk":
            fmt = self.string(a)
            value = self.string(b) if b"%s" in fmt else b & 0xffffffff
            self.events.append((fmt, value if b"%" in fmt else None))
        else:
            raise AssertionError("Unexpected service: " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def mode(self, value):
        self.events = []
        self.put(MEM + 0x1000, value + b"\0")
        self.u64(self.symbols["boot_mode"], MEM + 0x1000)
        self.u32(self.symbols["debug_policy"], 0x15)
        self.u32(self.symbols["g_boot_mode"], 0xdeadbeef)
        ret = self.invoke("init_module") & 0xffffffff
        return ret, self.read(self.symbols["g_boot_mode"], 4), self.read(self.symbols["debug_policy"], 4), self.events

    def flags(self, policy, secboot, reset, mode):
        for symbol, value in (("debug_policy", policy), ("secboot_status", secboot),
                              ("s2_warm_reset", reset), ("g_boot_mode", mode)):
            self.u32(self.symbols[symbol], value)
        names = ("socinfo_get_ftm_flag", "socinfo_get_ffbm_flag", "socinfo_get_charger_flag",
                 "zte_get_boot_mode", "is_kernel_log_driver_enabled", "is_dm_verity_disabled",
                 "is_fastboot_enabled", "is_kernel_log_limit_disabled", "is_adb_tradefed_enabled",
                 "is_secboot_device", "is_s2_warm_reset")
        return tuple(self.invoke(name) & 0xffffffff for name in names)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    stock, candidate = Kmparam(args.stock), Kmparam(args.candidate)
    modes = (b"normal", b"", b"ffbm-99", b"ffbm-02", b"recovery", b"charger",
             b"ffbm-99-extra", b"ffbm-02-extra", b"recovery-extra", b"charger-extra",
             b"ffbm-0", b"Recovery", b"unknown")
    failures = []
    for value in modes:
        if stock.mode(value) != candidate.mode(value):
            failures.append("mode " + repr(value))
    count = 0
    for policy in (*range(256), 0x80000000, 0xffffffff):
        for secboot, reset, mode in ((0, 0, 0), (1, 1, 1), (0xffffffff, 7, 5),
                                     (2, 3, 3), (0, 0, 0xffffffff)):
            count += 1
            if stock.flags(policy, secboot, reset, mode) != candidate.flags(policy, secboot, reset, mode):
                failures.append(f"flags {policy:x} {secboot:x} {reset:x} {mode:x}")
    report = {"stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
              "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
              "mode_cases": len(modes), "flag_cases": count, "differences": failures,
              "scope": "ARM64 emulation with modeled printk and strncmp, no kernel execution"}
    result = json.dumps(report, indent=2) + "\n"
    if args.output:
        args.output.write_text(result)
    print(result, end="")
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
