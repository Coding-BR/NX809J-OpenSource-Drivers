#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare GPIO callback dispatch, argument widths and CFI checks."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_cfi_callbacks import RegisteredCallbacks, SLOTS, TYPE_IDS, CALLBACK
from test_zte_tpd_gestures import DEVICE, STACK, STOP, arm

FUNCTIONS = ("set_gpio_mode", "tpd_reset_gpio_output")


class Gpio(RegisteredCallbacks):
    functions = FUNCTIONS

    def run_gpio(self, name, present, valid, value, result):
        uc = self.uc
        self.name, self.result, self.events, self.trap = name, result, [], None
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(DEVICE + SLOTS[name], struct.pack("<Q", CALLBACK if present else 0))
        uc.mem_write(CALLBACK - 4, struct.pack("<II", TYPE_IDS[name] if valid else TYPE_IDS[name] ^ 1,
                                               0xd65f03c0))
        for reg, val in ((arm.UC_ARM64_REG_X0, value), (arm.UC_ARM64_REG_X30, STOP),
                         (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.fn[name][0], STOP, count=4000)
        assert self.trap or uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        returned = self.x_result() if name == "set_gpio_mode" and not self.trap else None
        trap = self.trap
        if trap:
            immediate, target, expected = trap
            # The low bits identify the compiler-selected target register.
            trap = (immediate & ~31, target, expected)
        return returned, tuple(self.events), trap

    def x_result(self):
        return self.uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    old, new = (Gpio(path) for path in (a.stock, a.candidate))
    count = 0
    for case in itertools.product(FUNCTIONS, (False, True), (False, True), (0, 1, 2, 127, 255), (0, -5)):
        x, y = old.run_gpio(*case), new.run_gpio(*case)
        if x != y:
            raise AssertionError((case, x, y))
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope="GPIO callback arguments and CFI checks. Trap register selection is normalized."), indent=2))


if __name__ == "__main__":
    main()
