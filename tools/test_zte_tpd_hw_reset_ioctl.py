#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the hardware reset ioctl with modeled callbacks and user copies."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from test_zte_tpd_ioctls import Ioctl, SYN, TCM, HW, USER, PARAM, TEXT, arm


class ResetIoctl(Ioctl):
    def __init__(self, path):
        super().__init__(path)
        start, _ = self.fn[self.functions[0]]
        self.uc.hook_add(UC_HOOK_CODE, self.configure, begin=start, end=start)
        with path.open("rb") as f:
            elf = ELFFile(f)
            symbol, = elf.get_section_by_name(".symtab").get_symbol_by_name("syna_tcm_get_event_data")
            address = TEXT + symbol["st_value"]
        self.uc.hook_add(UC_HOOK_CODE, self.event, begin=address, end=address)

    def event(self, uc, pc, size, ctx):
        tcm, code, data = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(3))
        assert tcm == TCM and code and not data
        self.calls.append(("event",))
        uc.reg_write(arm.UC_ARM64_REG_X0, 0)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def configure(self, uc, pc, size, ctx):
        uc.mem_write(SYN + 0x582, bytes([self.connected]))
        uc.mem_write(SYN + 0x57c, struct.pack("<I", self.power))
        uc.mem_write(HW + 0xbc, bytes([self.irq]))
        uc.mem_write(USER, struct.pack("<IIQ", self.length, self.capacity, PARAM))
        uc.mem_write(PARAM, struct.pack("<BHH", self.skip, self.active, self.delay))

    def service(self, uc, pc, size, ctx):
        name = self.stubs.get(pc)
        if name in ("__arch_copy_from_user", "raw_copy_from_user"):
            y = uc.reg_read(arm.UC_ARM64_REG_X1)
            n = uc.reg_read(arm.UC_ARM64_REG_X2)
            if y == PARAM and self.copy_fail:
                self.calls.append(("payload_copy_failed", n))
                uc.reg_write(arm.UC_ARM64_REG_X0, n)
                return
        super().service(uc, pc, size, ctx)

    def check(self, connected, power, irq, present, firmware, result, skip, active, delay,
              length, capacity, fail):
        self.connected, self.power, self.irq = connected, power, irq
        self.skip, self.active, self.delay = skip, active, delay
        self.length, self.capacity, self.copy_fail = length, capacity, fail
        return self.run(27, 0, present, result, 0, (0, 0), (0, 0), firmware)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for n in ("stock", "candidate"):
        p.add_argument("--" + n, type=Path, required=True)
    a = p.parse_args()
    old, new = (ResetIoctl(path) for path in (a.stock, a.candidate))
    cases = itertools.product((0, 1), (0, 3), (0, 1), (False, True), (0, 1),
                              (0, -5), (0, 1, 2), (0, 42), (0, 75),
                              ((4, 5), (5, 4), (5, 5)), (False, True))
    count = 0
    for *fields, sizes, fail in cases:
        case = (*fields, *sizes, fail)
        x, y = (m.check(*case) for m in (old, new))
        if x != y:
            raise AssertionError((case, x, y))
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope="Hardware reset timing, callbacks, user copies and state modeled."), indent=2))


if __name__ == "__main__":
    main()
