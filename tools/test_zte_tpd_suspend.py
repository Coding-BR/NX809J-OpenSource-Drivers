#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare suspend decisions with mocked touch and IRQ services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from test_zte_tpd_buffer_copy import BufferCopy, CODE, MEM, STACK, STUB, STOP, arm
from test_zte_tpd_static_config import put
from test_zte_tpd_dev_probe import TASK

DEV, SYNA, HW, TCM = (MEM+n*0x1000 for n in (8, 9, 10, 11))
IRQ = STUB + 0xe00


class Suspend(BufferCopy):
    extra_stubs = ("syna_dev_enable_lowpwr_gesture", "syna_tcm_sleep", "msleep",
                   "syna_dev_free_input_events", "syna_tcm_clear_command_processing", "__stack_chk_fail")

    def __init__(self, path):
        super().__init__(path, 0, "syna_dev_suspend")
        self.uc.mem_map(TASK, 0x80000)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, TASK)
        put(self.uc, TASK+0x710, "<Q", 0x12345678)
        put(self.uc, IRQ-4, "<II", 0x342e61b1, 0xd65f03c0)
        self.stubs[IRQ] = "enable_irq"
        # The stock ELF contains a direct local branch without a relocation.
        with path.open("rb") as f:
            symbols = ELFFile(f).get_section_by_name(".symtab")
            selected = (symbols.get_symbol_by_name("syna_dev_suspend") or [])[0]
            targets = {CODE + sym["st_value"]: name for name in self.extra_stubs
                       for sym in symbols.get_symbol_by_name(name) or []
                       if sym["st_shndx"] == selected["st_shndx"]}
            for pc in range(self.start, self.start + selected["st_size"], 4):
                word, = struct.unpack("<I", self.uc.mem_read(pc, 4))
                if word & 0xfc000000 != 0x94000000:
                    continue
                delta = word & 0x03ffffff
                if delta & 0x02000000:
                    delta -= 0x04000000
                target = pc + delta * 4
                if target in targets:
                    stub = STUB + 0xc00 + 4 * len(self.stubs)
                    self.stubs[stub] = targets[target]
                    self.uc.mem_write(stub, struct.pack("<I", 0xd65f03c0))
                    self.uc.mem_write(pc, struct.pack("<I", 0x94000000 | (((stub-pc) >> 2) & 0x03ffffff)))


    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(3))
        result = 0
        if name == "_printk":
            pass
        elif name == "__stack_chk_fail":
            raise ValueError("Stack check failed")
        elif name in ("syna_dev_enable_lowpwr_gesture", "syna_tcm_sleep"):
            self.calls.append((name, x, y & 0xffffffff, z & 0xffffffff))
            result = self.case["result"]
        elif name == "msleep":
            self.calls.append((name, x))
        elif name in ("syna_dev_free_input_events", "syna_tcm_clear_command_processing"):
            self.calls.append((name, x))
        elif name == "enable_irq":
            self.calls.append((name, x, y & 0xffffffff))
            result = -5
        else:
            raise ValueError("Unexpected service " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run_case(self, case):
        uc = self.uc
        self.case, self.calls = case, []
        uc.mem_write(DEV, bytes(0x5000))
        put(uc, DEV+0x98, "<Q", SYNA if case.get("tcm_present", True) else 0)
        put(uc, SYNA, "<Q", TCM if case.get("tcm_dev_present", True) else 0)
        put(uc, SYNA+0x270, "<Q", HW if case.get("hw_present", True) else 0)
        put(uc, HW+8+0x38, "<Q", IRQ if case["irq_callback"] else 0)
        put(uc, HW+0xb8, "<iB", case["irq_id"], case["irq_enabled"])
        put(uc, TCM+0x20c, "<I", 37)
        put(uc, SYNA+0x57c, "<I", case["power"])
        put(uc, SYNA+0x580, "<BBB", case["skip"], 0x7f, 1)
        put(uc, SYNA+0x5b0, "<I", case["gesture_a"])
        put(uc, SYNA+0x5c4, "<I", case["gesture_b"])
        put(uc, SYNA+0x5e0, "<I", 123)
        for reg, value in ((arm.UC_ARM64_REG_X0, DEV), (arm.UC_ARM64_REG_X30, STOP),
                           (arm.UC_ARM64_REG_SP, STACK+0xfff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.start, STOP, count=5000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Suspend did not return")
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                bytes(uc.mem_read(SYNA+0x57c, 6)), bytes(uc.mem_read(SYNA+0x5e0, 4)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = (Suspend(path) for path in (a.stock, a.candidate))
    count = failed = 0
    examples = []
    for power, ga, gb, skip, irq_id, irq_enabled, irq_callback, result in itertools.product(
            (0, 1, 2, 3), (0, 1), (0, 2), (0, 1, 2, 3), (0, 1), (0, 1, 2, 3),
            (False, True), (-5, 0, 1)):
        case = dict(power=power, gesture_a=ga, gesture_b=gb, skip=skip, irq_id=irq_id,
                    irq_enabled=irq_enabled, irq_callback=irq_callback, result=result)
        old, new = stock.run_case(case), candidate.run_case(case)
        count += 1
        if old != new:
            failed += 1
            if len(examples) < 5:
                examples.append(dict(case=case, stock=str(old), candidate=str(new)))
    # Invalid objects are not executed on stock, which dereferences them.
    safety_cases = 0
    for missing in ("tcm_present", "hw_present", "tcm_dev_present"):
        case = dict(power=1, gesture_a=0, gesture_b=0, skip=0, irq_id=0,
                    irq_enabled=0, irq_callback=False, result=0)
        case[missing] = False
        result, calls, _, _ = candidate.run_case(case)
        assert result == 0xfffffffb and calls == []
        safety_cases += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-failed, match=not failed, examples=examples,
                          invalid_object_safety_cases=safety_cases,
                          device_access=False, scope="Valid device objects and mocked services. Invalid objects are tested only on the candidate."),
                     indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
