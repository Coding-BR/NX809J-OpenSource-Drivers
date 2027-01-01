#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare BBAT status reads and callback types with modeled kernel services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_cover_reads import CoverReaders
from test_zte_tpd_level_reads import CALLBACK, CALLBACK_TYPE, OUTPUT
from test_zte_tpd_gestures import DEVICE, STACK, STOP, arm


class Bbat(CoverReaders):
    functions = ("tp_BBAT_test_read",)
    services = dict.fromkeys(("_printk", "snprintf", "simple_read_from_buffer", "__stack_chk_fail"), 0)

    def callback(self, uc, pc, size, context):
        assert self.x(0) == DEVICE
        self.events.append(("callback",))
        uc.reg_write(arm.UC_ARM64_REG_X0, self.result & 0xffffffff)

    def service(self, uc, pc, size, context):
        if pc == CALLBACK:
            return
        name = self.stubs[pc]
        x, y, z, w = (self.x(i) for i in range(4))
        result = 0
        if name == "snprintf":
            assert bytes(uc.mem_read(z, 4)) == b"%d\n\0" and y == 10
            value = w & 0xffffffff
            if value >= 0x80000000:
                value -= 0x100000000
            text = f"{value}\n".encode()
            uc.mem_write(x, text[:y-1] + b"\0")
            self.events.append(("format", text))
            result = len(text)
        elif name == "simple_read_from_buffer":
            length = self.x(4)
            pos = int.from_bytes(uc.mem_read(z, 8), "little")
            assert x == OUTPUT and pos == 0
            result = min(y, length)
            if result:
                uc.mem_write(x, bytes(uc.mem_read(w, result)))
            uc.mem_write(z, struct.pack("<Q", result))
            self.events.append(("read", y, length))
        elif name == "__stack_chk_fail":
            raise AssertionError("Stack check failed")
        elif name != "_printk":
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result)

    def run(self, presence, result, state, count, offset):
        uc = self.uc
        self.result, self.events, self.trap = result, [], None
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(DEVICE + 20, bytes([state]))
        uc.mem_write(DEVICE + 0xfe8, struct.pack("<Q", CALLBACK if presence else 0))
        uc.mem_write(CALLBACK - 4, struct.pack("<II", CALLBACK_TYPE ^ (presence == 2), 0xd65f03c0))
        uc.mem_write(OUTPUT, bytes([0xa5]) * 0x1000)
        uc.mem_write(OUTPUT + 0x100, struct.pack("<Q", offset))
        uc.mem_write(STACK + 0x1000 + 1808, struct.pack("<Q", 0x123456789abcdef0))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK + 0x1000)
        for reg, val in ((arm.UC_ARM64_REG_X0, 0), (arm.UC_ARM64_REG_X1, OUTPUT),
                         (arm.UC_ARM64_REG_X2, count), (arm.UC_ARM64_REG_X3, OUTPUT + 0x100),
                         (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.fn["tp_BBAT_test_read"][0], STOP, count=4000)
        assert self.trap or uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (None if self.trap else self.x(0), bytes(uc.mem_read(OUTPUT, 32)),
                int.from_bytes(uc.mem_read(OUTPUT + 0x100, 8), "little"),
                tuple(self.events), self.trap)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--report-only", action="store_true")
    a = p.parse_args()
    stock, candidate = (Bbat(path) for path in (a.stock, a.candidate))
    count = calls = traps = 0
    differences = []
    for case in itertools.product((0, 1, 2), (-1, 0, 1, 2), (0, 1, 255),
                                  (0, 1, 2, 10), (0, 1, 5)):
        x, y = stock.run(*case), candidate.run(*case)
        present, value, state, size, pos = case
        if pos:
            assert x[:5] == (0, bytes([0xa5])*32, pos, (), None)
        elif present == 2:
            assert x[4] == (0x8228, True, CALLBACK_TYPE)
        else:
            text = f"{value if present else 2 * (state == 0)}\n".encode()
            n = min(size, len(text))
            assert x[0] == n and x[1][:n] == text[:n] and x[2] == n
        if x != y:
            differences.append(dict(case=case, stock_trap=x[4], candidate_trap=y[4],
                                    stock_return=x[0], candidate_return=y[0]))
        count += 1
        calls += ("callback",) in x[3]
        traps += bool(x[4])
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-len(differences), match=not differences,
                          differences=len(differences), examples=differences[:6], callback_cases=calls,
                          cfi_trap_cases=traps, device_access=False,
                          scope="BBAT read with modeled callback, formatting and user copies."), indent=2))
    if differences and not a.report_only:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
