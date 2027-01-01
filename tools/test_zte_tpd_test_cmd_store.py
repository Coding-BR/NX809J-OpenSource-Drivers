#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the firmware self-test command against the stock ARM64 module."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from test_zte_tpd_gestures import Touch, DEVICE, STOP, STACK, arm

MEM = 0xb00000
TCM = MEM + 0x1000
CDEV = DEVICE
HW_IF = 0xd00000
FUNCTION = "tpd_test_cmd_store"
TESTS = ("syna_testing_pt01_zte", "syna_testing_pt05_zte",
         "syna_testing_pt0a_zte")


class TestCommand(Touch):
    functions = (FUNCTION,)
    services = dict.fromkeys(("_printk", *TESTS, "syna_spi_hw_reset"), 2)

    def __init__(self, path):
        super().__init__(path)
        self.uc.mem_map(MEM, 0x10000)
        with path.open("rb") as stream:
            elf = ELFFile(stream)
            symbols = elf.get_section_by_name(".symtab")
            self.tcm_offset = 0x57c
            self.syna_offset = 0xdb8
            self.module_sha256 = hashlib.sha256(path.read_bytes()).hexdigest()
            self.rodata = elf.get_section_by_name(".rodata.str1.1").data()

    def cstring(self, address):
        if not address:
            return None
        try:
            raw = bytes(self.uc.mem_read(address, 256)).split(b"\0", 1)[0]
        except Exception:
            return hex(address)
        return raw.decode("utf-8", errors="replace")

    def service(self, uc, pc, size, context):
        name = self.stubs[pc]
        x0 = uc.reg_read(arm.UC_ARM64_REG_X0)
        x1 = uc.reg_read(arm.UC_ARM64_REG_X1)
        result = 0
        if name == "_printk":
            self.calls.append(("printk", self.cstring(x0), self.cstring(x1)))
        elif name in TESTS:
            self.calls.append((name, x0))
            result = self.results[name]
        elif name == "syna_spi_hw_reset":
            self.calls.append((name, x0))
        else:
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run(self, power_state, results):
        uc = self.uc
        self.results = dict(zip(TESTS, results))
        self.calls = []
        uc.mem_write(CDEV, bytes(0x2000))
        uc.mem_write(TCM, bytes(0x1000))
        uc.mem_write(CDEV + self.syna_offset, struct.pack("<Q", TCM))
        uc.mem_write(TCM + self.tcm_offset, struct.pack("<I", power_state))
        uc.mem_write(TCM + 0x270, struct.pack("<Q", HW_IF))
        uc.reg_write(arm.UC_ARM64_REG_X0, CDEV)
        uc.reg_write(arm.UC_ARM64_REG_X1, 0)
        uc.reg_write(arm.UC_ARM64_REG_X2, 0)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
        uc.emu_start(self.fn[FUNCTION][0], STOP, count=30000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("test command did not return")
        return uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy()

    def invalid(self, missing):
        uc = self.uc
        self.calls = []
        uc.mem_write(CDEV, bytes(0x2000))
        uc.mem_write(TCM, bytes(0x1000))
        if missing != "cdev":
            uc.mem_write(CDEV + self.syna_offset,
                         struct.pack("<Q", 0 if missing == "tcm" else TCM))
            uc.mem_write(TCM + 0x270,
                         struct.pack("<Q", 0 if missing == "hw_if" else HW_IF))
        for reg, value in ((arm.UC_ARM64_REG_X0, 0 if missing == "cdev" else CDEV),
                           (arm.UC_ARM64_REG_X1, 0), (arm.UC_ARM64_REG_X2, 0),
                           (arm.UC_ARM64_REG_X30, STOP),
                           (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn[FUNCTION][0], STOP, count=10000)
        return (uc.reg_read(arm.UC_ARM64_REG_PC) == STOP and
                (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff) == 0xffffffea and
                not self.calls)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = TestCommand(args.stock), TestCommand(args.candidate)
    results = (0, 1, -1, -12)
    failures = []
    count = 0
    for power_state, values in itertools.product((0, 1, 2, 3, 0xffffffff),
                                                 itertools.product(results, repeat=3)):
        count += 1
        old, new = stock.run(power_state, values), candidate.run(power_state, values)
        if old != new:
            failures.append(dict(power_state=power_state, results=values,
                                 stock=old, candidate=new))
    guards = [candidate.invalid(missing) for missing in ("cdev", "tcm", "hw_if")]
    report = dict(stock_sha256=stock.module_sha256,
                  candidate_sha256=candidate.module_sha256, case_count=count,
                  passed=count-len(failures), match=not failures,
                  invalid_input_guards_passed=sum(guards),
                  invalid_input_guard_cases=len(guards), device_access=False,
                  scope="Self-test ordering, power-state gate, error propagation, reset and logging")
    if failures:
        report["failures"] = failures[:8]
    print(json.dumps(report, indent=2))
    if failures or not all(guards):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
