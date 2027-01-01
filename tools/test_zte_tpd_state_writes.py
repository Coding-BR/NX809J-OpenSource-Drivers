#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare state commands with modeled parsing and controller callbacks."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_setting_writes import Writes, USER, CALLBACK
from test_zte_tpd_gestures import DEVICE, STACK, STOP, arm

OFFSETS = {"tp_smart_cover_write": 0xe40, "tp_glove_write": 0xe50,
           "tp_fold_state_write": 0xfc0}


class StateWrites(Writes):
    functions = tuple(OFFSETS)

    def run(self, name, data, callback, fail_command):
        uc = self.uc
        self.data, self.events, self.fail_command = data, [], fail_command
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(DEVICE + OFFSETS[name], struct.pack("<Q", CALLBACK if callback else 0))
        uc.mem_write(USER, data or b"\0")
        uc.mem_write(STACK + 0x1000 + 1808, struct.pack("<Q", 0x123456789abcdef0))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK + 0x1000)
        for reg, value in ((arm.UC_ARM64_REG_X0, 0), (arm.UC_ARM64_REG_X1, USER),
                           (arm.UC_ARM64_REG_X2, len(data)), (arm.UC_ARM64_REG_X3, 0),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn[name][0], STOP, count=4000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return self.x(0), tuple(self.events), bytes(uc.mem_read(DEVICE, 0x2000))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    old, new = (StateWrites(path) for path in (a.stock, a.candidate))
    cases = 0
    for case in itertools.product(OFFSETS, (b"0\n", b"1", b"2", b"255", b"4294967295", b"x", b""),
                                  (False, True), (False, True)):
        x, y = old.run(*case), new.run(*case)
        if x != y:
            raise AssertionError((case, x[:2], y[:2], x[2] == y[2]))
        _, data, callback, _ = case
        text = data.removesuffix(b"\n")
        valid = bool(text) and all(48 <= byte <= 57 for byte in text)
        assert x[0] == (len(data) if valid else (1 << 64) - 22)
        assert x[1] == ((int(int(text) != 0),) if valid and callback else ())
        cases += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=cases, passed=cases, match=True, device_access=False,
                          scope="Cover, glove and fold commands with modeled parsing and callbacks."), indent=2))


if __name__ == "__main__":
    main()
