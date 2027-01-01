#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare firmware sysfs transfer paths with modeled kernel services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_gestures import Touch, DEVICE, INPUT, STACK, STOP, arm

FW, DATA, OUTPUT = 0xb10000, 0xb20000, 0xb30000
FUNCTIONS = ("tpd_sysfs_fwimage_show", "tpd_sysfs_fwimage_store")


class FirmwareSysfs(Touch):
    functions = FUNCTIONS
    services = dict.fromkeys(("mutex_lock", "mutex_unlock", "vfree", "kfree", "memcpy",
                              "_printk", "__fortify_panic", "__stack_chk_fail"), 0)

    def __init__(self, path):
        super().__init__(path)
        for address in (FW, DATA, INPUT, OUTPUT):
            self.uc.mem_map(address, 4096)

    def x(self, i):
        return self.uc.reg_read(arm.UC_ARM64_REG_X0 + i)

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        a, b, c = (self.x(i) for i in range(3))
        result = 0
        if name in ("mutex_lock", "mutex_unlock"):
            assert a == DEVICE + 0xc60
            self.events.append((name,))
        elif name in ("vfree", "kfree"):
            assert a == (DATA if name == "vfree" else FW)
            self.events.append((name, a, bytes(uc.mem_read(FW, 16))))
        elif name == "memcpy":
            assert c <= 128
            if c:
                uc.mem_write(a, bytes(uc.mem_read(b, c)))
            self.events.append((name, a, b, c))
            result = a
        elif name != "_printk":
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result)

    def run(self, operation, state, size, position, count, offset):
        uc = self.uc
        self.events = []
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(FW, struct.pack("<QQQ", size, DATA if state == 2 else 0, 0))
        uc.mem_write(DEVICE + 0xc58, struct.pack("<Q", FW if state else 0))
        uc.mem_write(DEVICE + 0x448, struct.pack("<I", position))
        uc.mem_write(DATA, bytes(range(128)))
        uc.mem_write(INPUT, bytes(reversed(range(128))))
        uc.mem_write(OUTPUT, bytes([0xa5]) * 128)
        uc.mem_write(STACK + 0x1000 + 1808, struct.pack("<Q", 0x123456789abcdef0))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK + 0x1000)
        args = (0, 0, 0, OUTPUT if operation == FUNCTIONS[0] else INPUT, offset, count)
        for reg, val in [(arm.UC_ARM64_REG_X0 + i, v) for i, v in enumerate(args)] + [
                (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)]:
            uc.reg_write(reg, val)
        uc.emu_start(self.fn[operation][0], STOP, count=6000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (self.x(0), tuple(self.events), bytes(uc.mem_read(DEVICE, 0x2000)),
                bytes(uc.mem_read(FW, 24)), bytes(uc.mem_read(DATA, 128)),
                bytes(uc.mem_read(OUTPUT, 128)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    old, new = (FirmwareSysfs(path) for path in (a.stock, a.candidate))
    cases = 0
    for case in itertools.product(FUNCTIONS, range(3), (0, 1, 8), (0, 1, 8),
                                  (0, 1, 5, 16), (0, 99)):
        x, y = old.run(*case), new.run(*case)
        if x != y:
            raise AssertionError((case, x[:2], y[:2], [a == b for a, b in zip(x[2:], y[2:])]))
        cases += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=cases, passed=cases, match=True, device_access=False,
                          scope="Firmware sysfs transfers with modeled locks, copies and frees."), indent=2))


if __name__ == "__main__":
    main()
