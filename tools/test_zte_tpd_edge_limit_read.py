#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare edge-limit help and settings reads with modeled kernel services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_gestures import Touch, DEVICE, STACK, STOP, arm

OUT, BUF, CACHE = 0xb00000, 0xc00000, 0xd00000


class EdgeRead(Touch):
    functions = ("tp_edge_report_limit_read",)
    services = dict.fromkeys(("__kmalloc_cache_noprof", "memcpy", "snprintf",
                              "simple_read_from_buffer", "kfree", "_printk"), 0)
    external_data = {"kmalloc_caches": CACHE}
    extra_sections = ((".codetag.alloc_tags", 0xe00000),)

    def __init__(self, path):
        super().__init__(path)
        for addr, size in ((OUT, 0x1000), (BUF, 0x2000), (CACHE, 0x2000)):
            self.uc.mem_map(addr, size)
        self.uc.mem_write(CACHE + 0x60, struct.pack("<Q", CACHE + 0x1000))

    def x(self, i):
        return self.uc.reg_read(arm.UC_ARM64_REG_X0 + i)

    def cstring(self, addr, limit=512):
        data = bytearray()
        for i in range(limit):
            ch = self.uc.mem_read(addr+i, 1)[0]
            if not ch:
                return bytes(data)
            data.append(ch)
        raise AssertionError("Unterminated format")

    def service(self, uc, pc, size, context):
        name = self.stubs[pc]
        x, y, z, w, length = (self.x(i) for i in range(5))
        result = 0
        if name == "__kmalloc_cache_noprof":
            assert y == 3520 and z == 4096
            self.events.append(("alloc",))
            result = 0 if self.fail else BUF
        elif name == "memcpy":
            if z:
                uc.mem_write(x, bytes(uc.mem_read(y, z)))
            result = x
        elif name == "snprintf":
            fmt = self.cstring(z)
            assert 0 < y <= 4096 and BUF <= x < BUF + 4096
            text = fmt % (w & 0xffffffff) if b"%" in fmt else fmt
            uc.mem_write(x, text[:y-1] + b"\0")
            result = len(text)
        elif name == "simple_read_from_buffer":
            assert x == OUT and w == BUF and length < 4096
            pos = int.from_bytes(uc.mem_read(z, 8), "little")
            assert pos == 0
            data = bytes(uc.mem_read(w, length))
            self.events.append(("read", length, hashlib.sha256(data).hexdigest()))
            result = -14 if self.copy_fail else min(y, length)
            if result > 0:
                uc.mem_write(x, data[:result])
                uc.mem_write(z, struct.pack("<Q", result))
        elif name == "kfree":
            assert x == BUF
            self.events.append(("free",))
        elif name != "_printk":
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run(self, pattern, count, offset, fail, copy_fail):
        uc = self.uc
        self.events, self.fail, self.copy_fail = [], fail, copy_fail
        uc.mem_write(DEVICE, bytes(0x2000))
        for i in (27, 36, 37, 38, 39, 40, 41, 42, 52, 53, 54, 55, 56):
            uc.mem_write(DEVICE+i, bytes([(pattern * (i+3)) & 255]))
        for i in (60, 62):
            uc.mem_write(DEVICE+i, struct.pack("<H", (pattern * (i+5)*19) & 65535))
        uc.mem_write(BUF, bytes([0xa5])*4096)
        uc.mem_write(OUT, bytes([0xa5])*4096)
        uc.mem_write(OUT + 0x100, struct.pack("<Q", offset))
        uc.mem_write(STACK + 0x1000 + 1808, struct.pack("<Q", 0x123456789abcdef0))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK + 0x1000)
        for reg, val in ((arm.UC_ARM64_REG_X0, 0), (arm.UC_ARM64_REG_X1, OUT),
                         (arm.UC_ARM64_REG_X2, count), (arm.UC_ARM64_REG_X3, OUT+0x100),
                         (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK+0x3ff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.fn["tp_edge_report_limit_read"][0], STOP, count=30000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (self.x(0), bytes(uc.mem_read(OUT, 256)),
                bytes(uc.mem_read(OUT+0x100, 8)), tuple(self.events))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--report-only", action="store_true")
    a = p.parse_args()
    old, new = (EdgeRead(path) for path in (a.stock, a.candidate))
    cases = 0
    differences = []
    for case in itertools.product((0, 1, 2, 3, 7, 127, 255), (0, 1, 32, 128, 1024),
                                  (0, 1), (False, True), (False, True)):
        x, y = old.run(*case), new.run(*case)
        pattern, count, offset, fail, copy_fail = case
        if offset:
            assert x[0] == 0 and not x[3]
        elif fail:
            assert x[0] == 0xfffffffffffffff4 and x[3] == (("alloc",),)
        else:
            assert x[3][0] == ("alloc",) and x[3][-1] == ("free",)
            assert x[0] == x[3][1][1] > 628
        if x != y:
            differences.append(dict(case=case, stock_return=x[0], candidate_return=y[0],
                                    stock_events=x[3], candidate_events=y[3]))
        cases += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=cases, passed=cases-len(differences), match=not differences,
                          differences=len(differences), examples=differences[:4], device_access=False,
                          scope="Edge-limit help and settings formatting, allocation and user reads modeled."), indent=2))
    if differences and not a.report_only:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
