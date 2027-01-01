#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare successful log registration and existing-client behavior."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_zlog_notify import Notify, BUF, CLIENT, MASK, RODATA
from test_zte_tpd_gestures import DEVICE, STACK, STOP, arm


class Register(Notify):
    functions = ("tpd_zlog_register",)
    services = dict.fromkeys(("_printk", "zlog_register_client", "vmalloc_noprof",
                              "memset", "snprintf", "tpd_zlog_record_notify"), 0)
    extra_sections = ((".rodata", RODATA), (".codetag.alloc_tags", 0xf00000))

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z = (self.x(i) for i in range(3))
        result = 0
        if name == "zlog_register_client":
            fields = bytes(uc.mem_read(x, 48))
            module = int.from_bytes(fields[:4], "little")
            labels = tuple(self.string(int.from_bytes(fields[i:i+8], "little"))
                           for i in (8, 16, 24, 32))
            self.events.append(("register", module, labels))
            result = CLIENT if self.client_ok else 0
        elif name == "vmalloc_noprof":
            assert x == 2048
            self.events.append(("allocate", x))
            uc.mem_write(BUF, bytes([self.pattern])*2048)
            result = BUF
        elif name == "memset":
            if z:
                uc.mem_write(x, bytes([y & 255])*z)
            result = x
        elif name == "snprintf":
            data = self.formatted(self.string(z), 3)
            if y:
                uc.mem_write(x, data[:y-1]+b"\0")
            result = len(data)
        elif name == "tpd_zlog_record_notify":
            self.events.append(("notify", x & 0xffffffff,
                                bytes(uc.mem_read(DEVICE+0xbf0, 1))[0],
                                self.string(BUF)))
        elif name != "_printk":
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def run_register(self, existing, registered, client_ok, chip, pattern):
        uc = self.uc
        self.events, self.client_ok, self.pattern = [], client_ok, pattern
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(BUF, bytes([0x77])*2048)
        uc.mem_write(self.symbols["tpd_cdev"], struct.pack("<Q", DEVICE))
        uc.mem_write(DEVICE+0xa48, struct.pack("<Q", CLIENT if existing else 0))
        uc.mem_write(DEVICE+0xbf0, bytes([registered]))
        uc.mem_write(DEVICE+0xc00, bytes([chip]))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK+0x1000)
        for reg, value in ((arm.UC_ARM64_REG_X0, DEVICE), (arm.UC_ARM64_REG_X30, STOP),
                           (arm.UC_ARM64_REG_SP, STACK+0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn["tpd_zlog_register"][0], STOP, count=10000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (tuple(self.events), bytes(uc.mem_read(DEVICE, 0x2000)),
                bytes(uc.mem_read(BUF, 2048)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    p.add_argument("--report-only", action="store_true")
    a = p.parse_args()
    old, new = (Register(path) for path in (a.stock, a.candidate))
    total, matches, zeroed, unexpected, differences = 0, 0, 0, 0, []
    for case in itertools.product((False, True), (0, 1), (False, True),
                                  (0, 1, 128, 254, 255), (0, 0xa5)):
        x, y = old.run_register(*case), new.run_register(*case)
        total += 1
        if x == y:
            matches += 1
        else:
            existing, registered, client_ok, chip, pattern = case
            end = 0 if chip == 255 else x[2].find(b"\0")+1
            initialization_only = (not existing and client_ok and pattern != 0
                and (chip == 255 or end > 0) and x[:2] == y[:2]
                and x[2][:end] == y[2][:end]
                and x[2][end:] == bytes([pattern])*(2048-end)
                and not any(y[2][end:]))
            if initialization_only:
                zeroed += 1
            else:
                unexpected += 1
            if len(differences) < 4:
                differences.append(dict(case=case, reason="candidate clears allocation"
                    if initialization_only else "unexpected difference",
                    stock_events=repr(x[0]), candidate_events=repr(y[0])))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=total, passed=total-unexpected, match=matches==total,
                          exact_matches=matches,
                          initialization_differences=zeroed, unexpected_differences=unexpected,
                          examples=differences,
                          device_access=False, scope="Registration with successful allocation; allocator contents modeled."), indent=2))
    if unexpected and not a.report_only:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
