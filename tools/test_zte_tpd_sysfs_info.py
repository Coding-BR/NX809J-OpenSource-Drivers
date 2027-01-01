#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare sysfs information output with modeled kernel formatting."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import re
import struct

from test_zte_tpd_static_config import StaticConfig
from test_zte_tpd_buffer_copy import MEM, STACK, STOP, arm

KOBJ, PARENT, TCM, DEV, OUTPUT = (MEM + n * 0x1000 for n in range(1, 6))


def cstring(uc, addr):
    out = bytearray()
    for i in range(512):
        b = bytes(uc.mem_read(addr + i, 1))[0]
        if not b:
            return out.decode("ascii")
        out.append(b)
    raise ValueError("Unterminated format")


class Info(StaticConfig):
    extra_stubs = ("scnprintf", "__stack_chk_fail")

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        a, b = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(2))
        if name == "scnprintf":
            fmt = cstring(uc, uc.reg_read(arm.UC_ARM64_REG_X2))
            specs = re.findall(r"%[0-9]*[dsxX]", fmt)
            vals = []
            for i, spec in enumerate(specs, 3):
                value = uc.reg_read(arm.UC_ARM64_REG_X0 + i)
                if spec.endswith("s"):
                    vals.append(cstring(uc, value))
                else:
                    value &= 0xffffffff
                    vals.append(value - (1 << 32) if spec.endswith("d") and value & 0x80000000 else value)
            data = (fmt % tuple(vals)).encode() if specs else fmt.encode()
            data = data[:max(0, b - 1)]
            if b:
                uc.mem_write(a, data + b"\0")
            ret = len(data)
        elif name == "memcpy":
            n = uc.reg_read(arm.UC_ARM64_REG_X2)
            assert n <= 4096
            uc.mem_write(a, bytes(uc.mem_read(b, n)))
            ret = a
        elif name == "_printk":
            raise AssertionError("Unexpected diagnostic")
        else:
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, ret)

    def run_info(self, power, connected, mode, variant):
        uc = self.uc
        uc.mem_write(KOBJ, bytes(0x4000))
        uc.mem_write(KOBJ + 24, struct.pack("<Q", PARENT))
        uc.mem_write(PARENT + 0x98, struct.pack("<Q", TCM))
        uc.mem_write(TCM, struct.pack("<Q", DEV))
        uc.mem_write(TCM + 0x57c, struct.pack("<I", power))
        uc.mem_write(TCM + 0x582, bytes([connected]))
        uc.mem_write(TCM + 0x384, struct.pack("<I", 17 if variant else 0))
        uc.mem_write(DEV + 0x0c, struct.pack("<IIIIII", *( (0xffffffff, 100, 200, 10, 18, 32)
                                                         if variant else (123, 0, 0, 0, 0, 0))))
        uc.mem_write(DEV + 0x24, bytes(range(16)) if variant else bytes(16))
        uc.mem_write(DEV + 0x38, struct.pack("<II", 512 if variant else 0, 256 if variant else 0))
        uc.mem_write(DEV + 0x80, bytes([2, mode]) + (b"AB\0CD12345678901" if variant else b"0123456789abcdef"))
        uc.mem_write(OUTPUT, b"\xa5" * 4096)
        uc.mem_write(STACK + 0x1000 + 1808, struct.pack("<Q", 0x123456789abcdef0))
        for reg, val in ((arm.UC_ARM64_REG_SP_EL0, STACK + 0x1000),
                         (arm.UC_ARM64_REG_X0, KOBJ), (arm.UC_ARM64_REG_X1, 0),
                         (arm.UC_ARM64_REG_X2, OUTPUT), (arm.UC_ARM64_REG_X30, STOP),
                         (arm.UC_ARM64_REG_SP, STACK + 0xfff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.start, STOP, count=50000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        n = uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffffffffffff
        assert n < 4096
        return n, bytes(uc.mem_read(OUTPUT, 1024))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    old, new = (Info(path, "syna_sysfs_info_show") for path in (a.stock, a.candidate))
    cases = itertools.product((0, 1, 3), (0, 1, 2, 3), (0, 1, 11, 255), (0, 1))
    count, failures = 0, []
    for case in cases:
        x, y = old.run_info(*case), new.run_info(*case)
        count += 1
        if x != y:
            failures.append(dict(case=case, stock_length=x[0], candidate_length=y[0],
                                 stock=x[1][:x[0]].hex(), candidate=y[1][:y[0]].hex()))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-len(failures), match=not failures,
                          failures=failures[:3], device_access=False,
                          scope="Sysfs text and returned length with modeled formatting."), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
