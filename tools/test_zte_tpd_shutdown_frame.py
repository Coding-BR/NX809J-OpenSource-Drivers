#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare shutdown and frame reset ordering with modeled kernel services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_gestures import Touch, DEVICE, INPUT, STACK, STUB, STOP, arm

FRAME, LOG, CALLBACK = 0xb00000, 0xc00000, STUB + 0x800
TAG = 0x73fc0d79
FUNCTIONS = ("zte_reset_frame_list", "zte_touch_shutdown")


class ShutdownFrame(Touch):
    functions = FUNCTIONS
    services = dict.fromkeys(("mutex_lock", "mutex_unlock", "memset", "_printk",
                              "tpd_report_work_deinit", "tpd_resume_work_deinit",
                              "cancel_delayed_work_sync", "vfree", "__stack_chk_fail"), 0)

    def __init__(self, path):
        super().__init__(path)
        for address, size in ((INPUT, 4096), (FRAME, 0x32000), (LOG, 4096)):
            self.uc.mem_map(address, size)
        self.uc.mem_write(CALLBACK - 4, struct.pack("<II", TAG, 0xd65f03c0))

    def x(self, i):
        return self.uc.reg_read(arm.UC_ARM64_REG_X0 + i)

    def service(self, uc, pc, size, ctx):
        if pc == CALLBACK:
            assert self.x(0) == DEVICE
            self.events.append(("shutdown_callback",))
            result = 0
        else:
            name = self.stubs[pc]
            a, b, c = (self.x(i) for i in range(3))
            result = 0
            if name in ("mutex_lock", "mutex_unlock"):
                assert a == INPUT + 0x470
                self.events.append((name,))
            elif name == "memset":
                assert b == 0 and ((a == FRAME and c == 0x32000) or (a == INPUT + 0x43c and c == 8))
                uc.mem_write(a, bytes(c))
                if a == FRAME:
                    self.events.append((name, c))
                result = a
            elif name in ("tpd_report_work_deinit", "tpd_resume_work_deinit"):
                self.events.append((name,))
            elif name == "cancel_delayed_work_sync":
                assert a in (DEVICE + 0x8d0, DEVICE + 0xa50, DEVICE + 0x938)
                self.events.append((name, a - DEVICE, bytes(uc.mem_read(DEVICE + 0xbe8, 8))))
            elif name == "vfree":
                assert a in (0, LOG)
                self.events.append((name, a))
            elif name != "_printk":
                raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result)

    def run(self, function, callback, log, fill):
        uc = self.uc
        self.events = []
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(DEVICE + 0xf90, struct.pack("<Q", CALLBACK if callback else 0))
        uc.mem_write(DEVICE + 0xbe8, struct.pack("<Q", LOG if log else 0))
        uc.mem_write(INPUT, bytes([fill]) * 4096)
        uc.mem_write(INPUT + 0x460, struct.pack("<Q", FRAME))
        uc.mem_write(FRAME, bytes([fill]) * 0x32000)
        for reg, value in ((arm.UC_ARM64_REG_X0, INPUT if function == FUNCTIONS[0] else 0),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn[function][0], STOP, count=10000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (tuple(self.events), bytes(uc.mem_read(DEVICE, 0x2000)),
                bytes(uc.mem_read(INPUT + 0x430, 0x40)), bytes(uc.mem_read(FRAME, 0x32000)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    old, new = (ShutdownFrame(path) for path in (a.stock, a.candidate))
    count = 0
    for case in itertools.product(FUNCTIONS, (False, True), (False, True), (0, 0xa5)):
        x, y = old.run(*case), new.run(*case)
        if x != y:
            raise AssertionError((case, x[0], y[0], [a == b for a, b in zip(x[1:], y[1:])]))
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope="Frame reset and shutdown order with modeled work cancellation and callbacks."), indent=2))


if __name__ == "__main__":
    main()
