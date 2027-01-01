#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare touch file ownership and display reset state in ARM64."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_gestures import Touch, DEVICE, STACK, STOP, arm

FUNCTIONS = ("syna_open", "syna_release", "set_lcd_reset_processing", "get_lcd_panel_name")


class OpenSettings(Touch):
    functions = FUNCTIONS

    def run(self, name, private, reset):
        uc = self.uc
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(DEVICE + 32, struct.pack("<Q", private))
        uc.mem_write(DEVICE + 24, bytes([reset]))
        for reg, value in ((arm.UC_ARM64_REG_X0, reset if name == "set_lcd_reset_processing" else DEVICE),
                           (arm.UC_ARM64_REG_X1, DEVICE),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn[name][0], STOP, count=4000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        result = uc.reg_read(arm.UC_ARM64_REG_X0)
        if name == "get_lcd_panel_name":
            result = bytes(uc.mem_read(result, 32)).split(b"\0", 1)[0]
        elif name in ("set_lcd_reset_processing",):
            result = None  # void return
        else:
            result &= 0xffffffff
        return result, bytes(uc.mem_read(DEVICE, 0x2000))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    old, new = (OpenSettings(path) for path in (a.stock, a.candidate))
    cases = 0
    for case in itertools.product(FUNCTIONS, (0, 1184, 0x123456789000), (0, 1, 2, 127, 255)):
        x, y = old.run(*case), new.run(*case)
        if x != y:
            raise AssertionError((case, x[0], y[0]))
        name, private, reset = case
        if name == "syna_open":
            assert x[0] == 0 and int.from_bytes(x[1][32:40], "little") == (private - 1184) % (1 << 64)
        elif name == "syna_release":
            assert x[0] == 0 and int.from_bytes(x[1][32:40], "little") == private
        elif name == "set_lcd_reset_processing":
            assert x[1][24] == reset
        else:
            assert x[0] == b"Unknown_lcd"
        cases += 1
    print(json.dumps({"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                      "case_count": cases, "passed": cases, "match": True, "device_access": False,
                      "scope": "File private-data adjustment, release, display reset flag and panel name. Logging ignored."}, indent=2))


if __name__ == "__main__":
    main()
