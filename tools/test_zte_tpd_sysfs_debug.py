#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare debug sysfs control flow with mocked kernel services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from test_zte_tpd_buffer_copy import BufferCopy, CODE, MEM, STACK, STOP, arm
from test_zte_tpd_static_config import put
from test_zte_tpd_dev_probe import TASK

KOBJ, DEVICE, SYNA, SYSFS, OLD, NEW, INPUT = (MEM+n*0x1000 for n in range(8, 15))


class DebugStore(BufferCopy):
    extra_stubs = ("kstrtouint", "kobject_create_and_add", "sysfs_create_group",
                   "sysfs_remove_group", "kobject_put", "__stack_chk_fail")
    data_symbols = {"unused": 0}  # Map the ELF data sections for the group reference.

    def __init__(self, path):
        super().__init__(path, 0, "syna_sysfs_debug_store")
        self.uc.mem_map(TASK, 0x80000)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, TASK)
        put(self.uc, TASK+0x710, "<Q", 0x12345678)
        with path.open("rb") as f:
            elf = ELFFile(f)
            symbols = elf.get_section_by_name(".symtab").get_symbol_by_name("attr_debug_group")
            assert len(symbols) == 1
            sym = symbols[0]
            section = elf.get_section(sym["st_shndx"]).name
            self.group = {".data": 0x800000, ".bss": 0x700000, ".rodata": 0x300000}[section] + sym["st_value"]

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(3))
        result = 0
        if name == "_printk":
            pass
        elif name == "__stack_chk_fail":
            raise ValueError("Stack check failed")
        elif name == "kstrtouint":
            assert x == INPUT and y == 10
            self.calls.append((name, y))
            if not self.case["parse_error"]:
                put(uc, z, "<I", self.case["option"])
            result = -22 if self.case["parse_error"] else 0
        elif name == "kobject_create_and_add":
            assert bytes(uc.mem_read(x, 8)) == b"utility" + bytes(1) and y == SYSFS
            self.calls.append((name, "utility", y))
            result = 0 if self.case["create_error"] else NEW
        elif name in ("sysfs_create_group", "sysfs_remove_group"):
            assert y == self.group
            self.calls.append((name, x))
            if name == "sysfs_create_group":
                result = self.case["group_result"]
        elif name == "kobject_put":
            self.calls.append((name, x))
        else:
            raise ValueError("Unexpected service " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run_case(self, case):
        uc = self.uc
        self.case, self.calls = case, []
        uc.mem_write(KOBJ, bytes(0x7000))
        put(uc, KOBJ+0x18, "<Q", DEVICE)
        put(uc, DEVICE+0x98, "<Q", SYNA)
        put(uc, SYNA+0x398, "<QQ", SYSFS, OLD if case["existing"] else 0)
        for reg, value in ((arm.UC_ARM64_REG_X0, KOBJ), (arm.UC_ARM64_REG_X1, 0),
                           (arm.UC_ARM64_REG_X2, INPUT), (arm.UC_ARM64_REG_X3, case["count"]),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK+0xfff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.start, STOP, count=5000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Debug store did not return")
        utility, = struct.unpack("<Q", uc.mem_read(SYNA+0x3a0, 8))
        return uc.reg_read(arm.UC_ARM64_REG_X0), self.calls.copy(), utility


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = (DebugStore(path) for path in (a.stock, a.candidate))
    count = differences = failed = 0
    failures = []
    for parse_error, option, existing, create_error, group_result, size in itertools.product(
            (False, True), (0, 1, 2, 0xffffffff), (False, True), (False, True),
            (-12, 0, 1), (0, 1, 4096, 0x100000003)):
        case = dict(parse_error=parse_error, option=option, existing=existing,
                    create_error=create_error, group_result=group_result, count=size)
        old, new = stock.run_case(case), candidate.run_case(case)
        count += 1
        # Stock retains a freed kobject on group creation failure. The candidate
        # clears it after the same put, so a later disable cannot put it again.
        cleanup = (not parse_error and option == 1 and not existing and not create_error
                   and group_result < 0)
        if cleanup and old[:2] == new[:2] and old[2] == NEW and new[2] == 0:
            differences += 1
        elif old != new or cleanup:
            failed += 1
            if len(failures) < 5:
                failures.append(dict(case=case, stock=old, candidate=new))
    passed = count - failed
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=passed, match=not failures, examples=failures,
                          intentional_cleanup_cases=differences, device_access=False,
                          scope="Mocked parsing and sysfs services. Candidate clears the released kobject on group failure."),
                     indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
