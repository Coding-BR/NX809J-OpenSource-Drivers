#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare suspend command state and lock/callback ordering in emulation."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_cfi_callbacks import RegisteredCallbacks, USER, CALLBACK, TYPE_IDS
from test_zte_tpd_touch_parser import MEM
from test_zte_tpd_gestures import DEVICE, STACK, STOP, arm


class SuspendCommand(RegisteredCallbacks):
    functions = ("suspend_store",)

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        if name in ("mutex_lock", "mutex_unlock"):
            address = uc.reg_read(arm.UC_ARM64_REG_X0)
            assert address == DEVICE + 0xc60
            self.events.append((name, address))
        super().service(uc, pc, size, ctx)

    def callback(self, uc, pc, size, ctx):
        x, y = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(2))
        self.events.append(("callback", x, y, bytes(uc.mem_read(DEVICE + 22, 1))[0]))
        uc.reg_write(arm.UC_ARM64_REG_X0, 0)

    def run(self, initial, value, present, invalid):
        uc = self.uc
        self.value, self.invalid_input, self.result = value, invalid, 0
        self.events, self.trap = [], None
        uc.mem_write(MEM, bytes(0x10000))
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(DEVICE + 22, bytes([initial]))
        uc.mem_write(DEVICE + 0xe60, struct.pack("<Q", CALLBACK if present else 0))
        uc.mem_write(CALLBACK - 4, struct.pack("<II", TYPE_IDS["suspend_store"], 0xd65f03c0))
        uc.mem_write(USER, b"1\n\0")
        uc.mem_write(STACK + 0x1000 + 1808, struct.pack("<Q", 0x123456789abcdef0))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK + 0x1000)
        for reg, val in ((arm.UC_ARM64_REG_X0, 0), (arm.UC_ARM64_REG_X1, USER),
                         (arm.UC_ARM64_REG_X2, 2), (arm.UC_ARM64_REG_X3, 0),
                         (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.fn["suspend_store"][0], STOP, count=5000)
        assert not self.trap and uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & ((1 << 64) - 1), tuple(self.events),
                bytes(uc.mem_read(DEVICE, 0x2000)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    old, new = (SuspendCommand(path) for path in (a.stock, a.candidate))
    count = 0
    for case in itertools.product((0, 1), (0, 1, 2), (False, True), (False, True)):
        x, y = old.run(*case), new.run(*case)
        if x != y:
            raise AssertionError((case, x[:2], y[:2]))
        initial, value, present, invalid = case
        if invalid:
            assert x[:2] == ((1 << 64) - 22, ())
        else:
            expected = [("mutex_lock", DEVICE + 0xc60)]
            if initial != bool(value) and present:
                expected.append(("callback", DEVICE, 0, int(bool(value))))
            expected.append(("mutex_unlock", DEVICE + 0xc60))
            assert x[0] == 2 and x[1] == tuple(expected)
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope="Suspend state and lock/callback ordering with modeled services."), indent=2))


if __name__ == "__main__":
    main()
