#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare gesture and sleep settings in the stock and candidate ARM64 modules."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_gestures import Touch, DEVICE, STACK, STOP, arm

SYNA = 0xb00000
NAMES = ("tpd_set_singleaodgesture", "tpd_set_singlefpgesture",
         "tpd_set_singlegamegesture", "tpd_set_fake_sleep",
         "tpd_set_screen_off_awake", "tpd_set_one_key", "tpd_set_palm_mode",
         "tpd_enable_wakegesture")
GLOBALS = ("is_fake_sleep_mode", "is_screen_off_awake_mode")


class Settings(Touch):
    functions = NAMES
    extra_data = GLOBALS

    def __init__(self, path):
        super().__init__(path)
        self.uc.mem_map(SYNA, 0x2000)

    def run_setting(self, name, mode, flags, value, present):
        uc = self.uc
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(SYNA, bytes(0x2000))
        uc.mem_write(DEVICE + 0xdb8, struct.pack("<Q", SYNA if present else 0))
        uc.mem_write(SYNA + 351 * 4, struct.pack("<I", mode & 0xffffffff))
        uc.mem_write(SYNA + 364 * 4, struct.pack("<IIII", *flags))
        for symbol in GLOBALS:
            uc.mem_write(self.symbols[symbol], struct.pack("<I", 0x12345678))
        for reg, data in ((arm.UC_ARM64_REG_X0, DEVICE), (arm.UC_ARM64_REG_X1, value & 0xffffffff),
                          (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, data)
        uc.emu_start(self.fn[name][0], STOP, count=4000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        result = uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff
        return (result, bytes(uc.mem_read(DEVICE, 0x2000)), bytes(uc.mem_read(SYNA, 0x2000)),
                tuple(bytes(uc.mem_read(self.symbols[s], 4)) for s in GLOBALS))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    old, new = (Settings(path) for path in (a.stock, a.candidate))
    count, failures, examples = 0, 0, []
    for name in NAMES:
        for mode, flags, value in itertools.product(
            (-1, 0, 1, 2), ((0, 0, 0, 0), (1, 1, 0, 1), (0xffffffff, 2, 4, 8)),
            (-2147483648, -1, 0, 1, 2, 2147483647)
        ):
            # Only one_key handles a missing controller in the original.
            for present in ((True, False) if name == "tpd_set_one_key" else (True,)):
                case = (name, mode, flags, value, present)
                x, y = old.run_setting(*case), new.run_setting(*case)
                count += 1
                if x != y:
                    failures += 1
                    if len(examples) < 5:
                        examples.append(case)
    print(json.dumps({"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                      "case_count": count, "passed": count - failures, "match": failures == 0,
                      "examples": examples, "device_access": False,
                      "scope": "Controller state and return values for eight settings. Logging is ignored; no physical touch hardware."}, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
