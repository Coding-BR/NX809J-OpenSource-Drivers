#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare panel notification state transitions with modeled callbacks."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_gestures import Touch, STACK, STOP, DEVICE, arm


class PanelCallback(Touch):
    functions = ("syna_ts_panel_notifier_callback",)
    extra_data = ("panel_enter_low_power",)
    services = dict.fromkeys(("_printk", "__stack_chk_fail", "change_tp_state",
                              "ufp_notifier_cb", "ufp_report_lcd_state"), 0)

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        arg = uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff
        if name in ("change_tp_state", "ufp_notifier_cb"):
            self.events.append((name, arg))
        elif name in ("_printk", "ufp_report_lcd_state"):
            self.events.append((name,))
        else:
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, 0)

    def run_case(self, present, kind, early, low_power, tag):
        uc = self.uc
        self.events = []
        uc.mem_write(DEVICE, bytes(32))
        uc.mem_write(DEVICE, struct.pack("<I", kind))
        uc.mem_write(DEVICE + 12, bytes([early]))
        uc.mem_write(self.symbols["panel_enter_low_power"], bytes([low_power]))
        uc.mem_write(STACK + 0x1000 + 1808, struct.pack("<Q", 0x123456789abcdef0))
        for reg, value in ((arm.UC_ARM64_REG_SP_EL0, STACK + 0x1000),
                           (arm.UC_ARM64_REG_X0, tag),
                           (arm.UC_ARM64_REG_X1, DEVICE if present else 0),
                           (arm.UC_ARM64_REG_X2, DEVICE + 0x1000),
                           (arm.UC_ARM64_REG_X30, STOP),
                           (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn[self.functions[0]][0], STOP, count=10000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise AssertionError("Panel callback did not return")
        return tuple(self.events), bytes(uc.mem_read(self.symbols["panel_enter_low_power"], 1))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    old, new = (PanelCallback(path) for path in (a.stock, a.candidate))
    cases = list(itertools.product((False, True), (0, 1, 2, 3, 4, 255),
                                   (0, 1), (0, 1, 2, 255), (0, 1, 2)))
    failed, examples = 0, []
    for case in cases:
        x, y = old.run_case(*case), new.run_case(*case)
        if x != y:
            failed += 1
            if len(examples) < 3:
                examples.append(dict(case=case, stock=str(x), candidate=str(y)))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=len(cases), passed=len(cases)-failed, match=not failed,
                          examples=examples, device_access=False,
                          scope="Notification ordering and low-power state with modeled callbacks. Log text is not compared."), indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
