#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the proc probe status across chip IDs and firmware-ready flags."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_level_reads import Readers, OUTPUT
from test_zte_tpd_gestures import DEVICE, STACK, STOP, arm


class ProbeStatus(Readers):
    functions = ("tp_test_read",)

    def service(self, uc, pc, size, ctx):
        if self.stubs.get(pc) != "snprintf":
            return super().service(uc, pc, size, ctx)
        dest, limit, fmt, value = (self.x(i) for i in range(4))
        assert limit == 10 and bytes(uc.mem_read(fmt, 4)) == b"%d\n\0"
        text = f"{value & 0xffffffff}\n".encode()
        uc.mem_write(dest, text + b"\0")
        self.events.append(("snprintf", text))
        uc.reg_write(arm.UC_ARM64_REG_X0, len(text))

    def run_probe(self, chip, ready, count, offset):
        uc = self.uc
        self.events = []
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(DEVICE + 0xc00, bytes([chip]))
        uc.mem_write(DEVICE + 0x1d, bytes([ready]))
        uc.mem_write(OUTPUT, bytes([0xa5]) * 32)
        uc.mem_write(OUTPUT + 0x100, struct.pack("<Q", offset))
        uc.mem_write(STACK + 0x1000 + 1808, struct.pack("<Q", 0x123456789abcdef0))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK + 0x1000)
        for reg, val in ((arm.UC_ARM64_REG_X0, 0), (arm.UC_ARM64_REG_X1, OUTPUT),
                         (arm.UC_ARM64_REG_X2, count), (arm.UC_ARM64_REG_X3, OUTPUT + 0x100),
                         (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.fn["tp_test_read"][0], STOP, count=4000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (self.x(0), bytes(uc.mem_read(OUTPUT, 32)),
                int.from_bytes(uc.mem_read(OUTPUT + 0x100, 8), "little"), tuple(self.events))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    old, new = (ProbeStatus(path) for path in (a.stock, a.candidate))
    count = 0
    for case in itertools.product((0, 1, 127, 255), (0, 1, 2, 3), (0, 1, 30), (0, 1)):
        x, y = old.run_probe(*case), new.run_probe(*case)
        if x != y:
            raise AssertionError((case, x, y))
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope="Probe status formatting and reads with modeled user copies."), indent=2))


if __name__ == "__main__":
    main()
