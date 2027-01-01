#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare frame-device ioctl results with modeled wait and user-copy services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_ioctls import Ioctl, TASK, SYN, USER, STACK, STOP, arm

FILE = TASK + 0x1000


class FrameIoctl(Ioctl):
    functions = ("syna_ioctl",)

    def service(self, uc, pc, size, context):
        name = self.stubs[pc]
        x, y, n = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
        result = 0
        if name in ("__arch_copy_to_user", "raw_copy_to_user", "_copy_to_user"):
            assert x == USER and n == 4
            value = bytes(uc.mem_read(y, 4))
            self.calls.append(("copy", value.hex(), self.remaining))
            if self.remaining < 4:
                uc.mem_write(x, value[:4 - self.remaining])
            result = self.remaining
        elif name in ("mutex_lock", "mutex_unlock"):
            assert x == SYN + 0x470
            self.calls.append((name,))
            if name == "mutex_lock" and self.mutate:
                uc.mem_write(SYN + 0x438, struct.pack("<I", 0x11223344))
                uc.mem_write(SYN + 0x5e0, struct.pack("<I", 0x55667788))
        elif name == "init_wait_entry":
            self.calls.append((name, y & 0xffffffff))
        elif name == "prepare_to_wait_event":
            assert x == SYN + 0x448 and n == 1
            self.calls.append((name,))
            if self.interrupt:
                result = -512
        elif name == "schedule":
            self.calls.append((name,))
            self.schedules += 1
            if self.schedules >= self.wake:
                uc.mem_write(SYN + 0x468, struct.pack("<I", 1))
        elif name == "finish_wait":
            assert x == SYN + 0x448
            self.calls.append((name,))
        elif name in ("memset", "__memset"):
            assert n <= 128
            uc.mem_write(x, bytes([y & 255]) * n)
            result = x
        elif name in ("__check_object_size", "_check_object_size"):
            pass
        elif name == "__stack_chk_fail":
            raise AssertionError("Stack check failed")
        else:
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run_frame(self, cmd, enabled, ready, interrupt, wake, remaining, mutate):
        uc = self.uc
        self.calls, self.schedules = [], 0
        self.interrupt, self.wake, self.remaining, self.mutate = interrupt, wake, remaining, mutate
        uc.mem_write(FILE, bytes(0x100))
        uc.mem_write(FILE + 0x20, struct.pack("<Q", SYN))
        uc.mem_write(SYN, bytes(0x800))
        uc.mem_write(SYN + 0x438, struct.pack("<I", 0x12345678))
        uc.mem_write(SYN + 0x468, struct.pack("<I", ready))
        uc.mem_write(SYN + 0x5e0, struct.pack("<I", enabled))
        # Capture enable and signal occupy the same stock field.
        uc.mem_write(USER, b"\xaa" * 4)
        for reg, value in ((arm.UC_ARM64_REG_X0, FILE), (arm.UC_ARM64_REG_X1, cmd),
                           (arm.UC_ARM64_REG_X2, USER), (arm.UC_ARM64_REG_X30, STOP),
                           (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn[self.functions[0]][0], STOP, count=20000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise AssertionError("Frame ioctl did not return")
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffffffffffff,
                tuple(self.calls), bytes(uc.mem_read(SYN + 0x468, 4)),
                bytes(uc.mem_read(USER, 4)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    old, new = FrameIoctl(a.stock), FrameIoctl(a.candidate)
    failures, count = [], 0
    for case in itertools.product((0xc0047001, 0xc0047002, 0xc0047003, 0),
                                  (0, 1, 2), (0, 1, 2), (False, True), (1, 2),
                                  (0, 1, 4), (False, True)):
        x, y = old.run_frame(*case), new.run_frame(*case)
        count += 1
        if x != y:
            failures.append(dict(case=case, stock=str(x), candidate=str(y)))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-len(failures), match=not failures,
                          failures=failures[:4], device_access=False,
                          scope="Modeled frame wait, signal, length and user copies."), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
