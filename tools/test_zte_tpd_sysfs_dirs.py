#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare sysfs directory creation and removal with mocked kernel services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile
from test_zte_tpd_buffer_copy import BufferCopy, MEM, STACK, STOP, arm
from test_zte_tpd_static_config import put
from test_zte_tpd_dev_probe import TASK

SYNA, PDEV, DIR, UTILITY = (MEM+n*0x1000 for n in range(8, 12))
GROUPS = {"attr_group": 0x900000, "attr_debug_group": 0x900100}


class Directories(BufferCopy):
    data_symbols = GROUPS
    extra_stubs = ("kobject_create_and_add", "sysfs_create_group", "sysfs_remove_group",
                   "kobject_put", "syna_testing_create_dir", "syna_testing_remove_dir",
                   "__stack_chk_fail")

    def __init__(self, path, symbol):
        self.void = symbol.endswith("remove_dir")
        super().__init__(path, 0, symbol)
        self.uc.mem_map(TASK, 0x80000)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, TASK)
        put(self.uc, TASK+0x710, "<Q", 0x12345678)
        self.groups = dict(GROUPS)
        with path.open("rb") as f:
            elf = ELFFile(f)
            tab = elf.get_section_by_name(".symtab")
            for name in GROUPS:
                matches = tab.get_symbol_by_name(name) or []
                defined = [s for s in matches if isinstance(s["st_shndx"], int)]
                if defined:
                    sym = defined[0]
                    section = elf.get_section(sym["st_shndx"]).name
                    base = {".data": 0x800000, ".rodata": 0x300000, ".bss": 0x700000}[section]
                    self.groups[name] = base + sym["st_value"]

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(2))
        result = 0
        if name == "_printk":
            pass
        elif name == "__stack_chk_fail":
            raise AssertionError("Stack check failed")
        elif name == "kobject_create_and_add":
            assert bytes(uc.mem_read(x, 6)) == b"sysfs\0" and y == PDEV+0x10
            self.calls.append(name)
            result = DIR if self.case["create"] else 0
        elif name in ("sysfs_create_group", "sysfs_remove_group"):
            group = next(k for k, v in self.groups.items() if v == y)
            self.calls.append((name, x, group))
            if name == "sysfs_create_group":
                result = self.case["group_result"]
        elif name == "kobject_put":
            self.calls.append((name, x))
        elif name in ("syna_testing_create_dir", "syna_testing_remove_dir"):
            assert x == SYNA
            self.calls.append(name)
            if name == "syna_testing_create_dir":
                result = self.case["test_result"]
        else:
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run_case(self, case):
        uc = self.uc
        self.case, self.calls = case, []
        uc.mem_write(SYNA, bytes(0x4000))
        put(uc, SYNA+0x398, "<Q", DIR if case["dir"] else 0)
        put(uc, SYNA+0x3a0, "<Q", UTILITY if case["utility"] else 0)
        for reg, value in ((arm.UC_ARM64_REG_X0, SYNA if case["present"] else 0),
                           (arm.UC_ARM64_REG_X1, PDEV), (arm.UC_ARM64_REG_X30, STOP),
                           (arm.UC_ARM64_REG_SP, STACK+0xfff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.start, STOP, count=5000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (None if self.void else uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                bytes(uc.mem_read(SYNA+0x398, 16)).hex())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    count, failures = 0, []
    for symbol in ("syna_sysfs_create_dir", "syna_sysfs_remove_dir"):
        stock, candidate = (Directories(path, symbol) for path in (a.stock, a.candidate))
        if symbol.endswith("create_dir"):
            cases = (dict(present=True, dir=False, utility=False, create=c, group_result=g, test_result=t)
                     for c, g, t in itertools.product((False, True), (-5, 0, 1), (-22, 0, 1)))
        else:
            cases = (dict(present=p, dir=d, utility=u, create=False, group_result=0, test_result=0)
                     for p, d, u in itertools.product((False, True), repeat=3))
        for case in cases:
            x, y = stock.run_case(case), candidate.run_case(case)
            count += 1
            if x != y:
                failures.append(dict(symbol=symbol, case=case, stock=x, candidate=y))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-len(failures), match=not failures,
                          failures=failures[:3], device_access=False,
                          scope="Directory setup and cleanup with modeled kernel services."), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
