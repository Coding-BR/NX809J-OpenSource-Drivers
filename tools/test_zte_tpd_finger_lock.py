#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the finger-lock writer and its shared gesture state offline."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_gestures import Touch, DEVICE, STACK, STOP, arm

USER = 0xb00000
MASK = (1 << 64) - 1


class FingerLock(Touch):
    functions = ("set_finger_lock_flag",)
    extra_data = ("ufp_tp_ops",)
    services = dict.fromkeys(("_printk", "kstrtouint_from_user", "complete", "msleep",
                              "report_ufp_uevent", "__stack_chk_fail"), 0)

    def __init__(self, path):
        super().__init__(path)
        self.uc.mem_map(USER, 0x1000)

    def x(self, index):
        return self.uc.reg_read(arm.UC_ARM64_REG_X0 + index)

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name == "kstrtouint_from_user":
            assert a == USER and b == len(self.data) and c == 10
            text = self.data.removesuffix(b"\n")
            valid = bool(text) and all(48 <= ch <= 57 for ch in text)
            value = int(text) if valid else 1 << 32
            result = 0 if value <= 0xffffffff else -22
            if not result:
                uc.mem_write(d, struct.pack("<I", value))
        elif name == "complete":
            assert a == self.symbols["ufp_tp_ops"] + 0x80
            self.events.append(("complete",))
            done = int.from_bytes(uc.mem_read(a, 4), "little")
            uc.mem_write(a, struct.pack("<I", done + 1))
        elif name == "msleep":
            self.events.append(("sleep", a & 0xffffffff))
        elif name == "report_ufp_uevent":
            self.events.append(("uevent", a & 0xffffffff))
        elif name == "__stack_chk_fail":
            raise AssertionError("Stack check failed")
        elif name != "_printk":
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def run(self, data, low, high, third, game):
        uc, ops = self.uc, self.symbols["ufp_tp_ops"]
        self.data, self.events = data, []
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(ops, bytes(0xa8))
        uc.mem_write(ops + 0x80, struct.pack("<I", 3))
        uc.mem_write(ops + 0xa0, bytes((low, high, third)))
        uc.mem_write(DEVICE + 1112, struct.pack("<I", game))
        uc.mem_write(USER, data or b"\0")
        uc.mem_write(STACK + 0x1000 + 1808, struct.pack("<Q", 0x123456789abcdef0))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK + 0x1000)
        for reg, value in ((arm.UC_ARM64_REG_X0, 0), (arm.UC_ARM64_REG_X1, USER),
                           (arm.UC_ARM64_REG_X2, len(data)), (arm.UC_ARM64_REG_X3, 0),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn["set_finger_lock_flag"][0], STOP, count=4000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (self.x(0), tuple(self.events), bytes(uc.mem_read(DEVICE, 0x2000)),
                bytes(uc.mem_read(ops + 0x80, 4)), bytes(uc.mem_read(ops + 0xa0, 3)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--report-only", action="store_true", help="Report differences without failing")
    args = p.parse_args()
    stock, candidate = (FingerLock(path) for path in (args.stock, args.candidate))
    cases = completions = notifications = differences = 0
    examples = []
    for case in itertools.product((b"0", b"1\n", b"2", b"4294967295", b"-1", b"x", b""),
                                  (0, 1, 2), (0, 1), (0, 1), (0, 1)):
        left, right = stock.run(*case), candidate.run(*case)
        if left != right:
            differences += 1
            if len(examples) < 4:
                examples.append(dict(data=case[0].decode("ascii"), flags=case[1:],
                                     stock_events=left[1], candidate_events=right[1],
                                     stock_value=int.from_bytes(left[2][1140:1144], "little"),
                                     candidate_value=int.from_bytes(right[2][1140:1144], "little")))
        events = left[1]
        completions += ("complete",) in events
        notifications += ("uevent", 0) in events
        cases += 1
    assert completions and notifications
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          cases=cases, case_count=cases, passed=cases-differences,
                          match=differences == 0, differences=differences, examples=examples,
                          completions=completions, notifications=notifications, device_access=False,
                          limitations=["User parsing, completion and notifications are modeled.",
                                       "No physical touch or concurrent execution is tested."]), indent=2))
    if differences and not args.report_only:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
