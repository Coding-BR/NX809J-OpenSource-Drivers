#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare testing sysfs directory lifecycle with modeled kernel services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile
from test_zte_tpd_buffer_copy import BufferCopy, MEM, STACK, STOP, arm
from test_zte_tpd_static_config import put

SYNA, PARENT, DIR = (MEM+n*0x1000 for n in range(8, 11))
GROUP = 0x900000


class TestingDir(BufferCopy):
    data_symbols = {"attr_testing_group": GROUP}
    extra_stubs = ("kobject_create_and_add", "sysfs_create_group", "sysfs_remove_group",
                   "kobject_put", "__stack_chk_fail")

    def __init__(self, path, symbol):
        self.void = symbol.endswith("remove_dir")
        super().__init__(path, 0, symbol)
        self.group = GROUP
        with path.open("rb") as f:
            elf = ELFFile(f)
            syms = elf.get_section_by_name(".symtab").get_symbol_by_name("attr_testing_group") or []
            defined = [s for s in syms if isinstance(s["st_shndx"], int)]
            if defined:
                sym = defined[0]
                section = elf.get_section(sym["st_shndx"]).name
                self.group = {".data": 0x800000, ".rodata": 0x300000, ".bss": 0x700000}[section] + sym["st_value"]

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(2))
        result = 0
        if name == "_printk":
            pass
        elif name == "__stack_chk_fail":
            raise AssertionError("Stack check failed")
        elif name == "kobject_create_and_add":
            assert bytes(uc.mem_read(x, 8)) == b"testing\0" and y == PARENT
            self.calls.append(name)
            result = DIR if self.case["create"] else 0
        elif name in ("sysfs_create_group", "sysfs_remove_group"):
            assert y == self.group and x == DIR
            self.calls.append(name)
            if name == "sysfs_create_group":
                result = self.case["group_result"]
        elif name == "kobject_put":
            assert x == DIR
            self.calls.append(name)
        else:
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run_case(self, case):
        uc = self.uc
        self.case, self.calls = case, []
        uc.mem_write(SYNA, bytes(0x4000))
        put(uc, SYNA+0x398, "<Q", PARENT)
        put(uc, SYNA+0x3a8, "<Q", DIR if case["existing"] else 0)
        for reg, val in ((arm.UC_ARM64_REG_X0, SYNA), (arm.UC_ARM64_REG_X30, STOP),
                         (arm.UC_ARM64_REG_SP, STACK+0xfff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.start, STOP, count=5000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (None if self.void else uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff,
                self.calls.copy(), bytes(uc.mem_read(SYNA+0x3a8, 8)).hex())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    count, failures = 0, []
    for symbol in ("syna_testing_create_dir", "syna_testing_remove_dir"):
        stock, candidate = (TestingDir(path, symbol) for path in (a.stock, a.candidate))
        if symbol.endswith("create_dir"):
            cases = (dict(create=c, group_result=g, existing=e)
                     for c, g, e in itertools.product((False, True), (-5, 0, 1), (False, True)))
        else:
            cases = (dict(create=False, group_result=0, existing=e) for e in (False, True))
        for case in cases:
            x, y = stock.run_case(case), candidate.run_case(case)
            count += 1
            if x != y:
                failures.append(dict(symbol=symbol, case=case, stock=x, candidate=y))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-len(failures), match=not failures,
                          failures=failures[:3], device_access=False,
                          scope="Testing directory lifecycle with modeled kernel services."), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
