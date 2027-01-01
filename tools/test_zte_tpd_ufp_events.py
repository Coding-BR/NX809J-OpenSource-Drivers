#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare stateful UFP gesture notifications with modeled kernel services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from test_soc_fan_emulation import Module, MEM, STACK, MASK, arm

DEV, PDEV = MEM + 0x1000, MEM + 0x4000


def state_offset(path):
    """Find the function's private BSS byte from its ELF relocations."""
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        table = elf.get_section_by_name(".symtab")
        fn, = table.get_symbol_by_name("report_ufp_uevent")
        ops, = table.get_symbol_by_name("ufp_tp_ops")
        offsets = set()
        for section in elf.iter_sections():
            if section["sh_type"] != "SHT_RELA" or section["sh_info"] != fn["st_shndx"]:
                continue
            for rel in section.iter_relocations():
                if not fn["st_value"] <= rel["r_offset"] < fn["st_value"] + fn["st_size"]:
                    continue
                sym = table.get_symbol(rel["r_info_sym"])
                if sym["st_info"]["type"] == "STT_SECTION" and sym["st_shndx"] == ops["st_shndx"]:
                    offsets.add(sym["st_value"] + rel["r_addend"])
        assert len(offsets) == 1, offsets
        return offsets.pop() - ops["st_value"]


class Events(Module):
    def __init__(self, path):
        super().__init__(path, large_sections=True, extra_sections=(".rodata.str1.1",))
        self.ops = self.symbols["ufp_tp_ops"]
        self.area = self.ops + state_offset(path)
        self.queue = MEM + 0x6000

    def service(self, uc, pc, size, context):
        name = self.names[pc]
        a, b, c = (self.x(i) for i in range(3))
        if name == "kobject_uevent_env":
            assert a == PDEV + 0x10 and b == 2
            first, second = struct.unpack("<QQ", uc.mem_read(c, 16))
            strings = [self.string(first).decode()]
            if second:
                assert self.read(c + 16, 8) == 0
                strings.append(self.string(second).decode())
            self.events.append(("uevent", *strings))
        elif name == "pm_wakeup_ws_event":
            assert a == self.symbols["tp_wakeup"] and b == 2000 and c == 0
            self.events.append(("wake", 2000))
        elif name == "strcmp":
            left, right = self.string(a), self.string(b)
            uc.reg_write(arm.UC_ARM64_REG_X0, int(left != right))
            return
        elif name == "mod_delayed_work_on":
            delay = self.x(3)
            assert a == 32 and b == self.queue and c == self.ops + 0x10
            self.events.append(("schedule", delay))
        elif name == "complete":
            assert a == self.ops + 0x80
            self.events.append(("complete",))
            self.u32(a, self.read(a, 4) + 1)
        elif name == "__stack_chk_fail":
            raise AssertionError("Stack check failed")
        elif name != "_printk":
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, 0)

    def run(self, lcd, present, game, flags, sequence):
        self.events = []
        self.put(DEV, bytes(0x2000))
        self.put(self.ops, bytes(0xa8))
        self.byte(self.area, 0)
        self.u64(self.symbols["tpd_cdev"], DEV)
        self.u32(self.symbols["current_lcd_state"], lcd)
        self.u32(DEV + 1112, game)
        self.u64(self.ops, PDEV if present else 0)
        self.u64(self.ops + 0x78, self.queue)
        self.u32(self.ops + 0x80, 2)
        self.put(self.ops + 0xa0, bytes(flags))
        self.u64(MEM + 0x8000 + 0x710, 0x12345678)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, MEM + 0x8000)
        history = []
        for value in sequence:
            self.events = []
            self.invoke("report_ufp_uevent", value)
            history.append((tuple(self.events), self.read(self.area, 1),
                            bytes(self.uc.mem_read(self.ops + 0x80, 4)),
                            bytes(self.uc.mem_read(self.ops + 0xa0, 3)),
                            self.read(self.ops + 8, 4)))
        return history

    def run_gesture(self, event, pending, run_worker):
        self.events = []
        self.put(self.ops, bytes(0xa8))
        self.u64(self.ops, PDEV)
        self.u64(self.ops + 0x78, self.queue)
        self.u32(self.ops + 8, pending)
        self.put(MEM + 0x7000, event.encode() + b"\0")
        self.u64(MEM + 0x8000 + 0x710, 0x12345678)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, MEM + 0x8000)
        self.invoke("ufp_report_gesture_uevent", MEM + 0x7000)
        before = self.read(self.ops + 8, 4)
        if run_worker:
            self.invoke("ufp_single_tap_work", self.ops + 0x10)
        return tuple(self.events), before, self.read(self.ops + 8, 4)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--report-only", action="store_true")
    args = p.parse_args()
    stock, candidate = (Events(path) for path in (args.stock, args.candidate))
    cases = differences = emitted = completions = 0
    examples = []
    sequences = ((0,), (1,), (1, 1, 0, 0), (0, 2, 0, 1, 0), (1, 0, 1, 0))
    for lcd, present, game, flags, sequence in itertools.product(
            range(3), (False, True), (0, 1), ((0, 0, 0), (1, 1, 0), (1, 1, 1), (0, 1, 0)), sequences):
        left = stock.run(lcd, present, game, flags, sequence)
        right = candidate.run(lcd, present, game, flags, sequence)
        if left != right:
            differences += 1
            if len(examples) < 4:
                examples.append(dict(lcd=lcd, present=present, game=game, flags=flags, sequence=sequence,
                                     stock_events=[x[0] for x in left], candidate_events=[x[0] for x in right]))
        emitted += sum(event[0] == "uevent" for row in left for event in row[0])
        completions += sum(event[0] == "complete" for row in left for event in row[0])
        cases += 1
    gesture_cases = 0
    for case in itertools.product(("single_tap=true", "double_tap=true", "other", ""),
                                  (0, 1), (False, True)):
        left, right = stock.run_gesture(*case), candidate.run_gesture(*case)
        if left != right:
            differences += 1
            if len(examples) < 4:
                examples.append(dict(gesture=case, stock=left, candidate=right))
        event, pending, worker = case
        assert left[0][0] == ("uevent", event) and left[0][1] == ("wake", 2000)
        assert left[1] == (1 if event == "single_tap=true" else pending)
        assert left[2] == (0 if worker else left[1])
        gesture_cases += 1
    assert emitted and completions
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          cases=cases+gesture_cases, gesture_cases=gesture_cases, case_count=cases+gesture_cases,
                          passed=cases+gesture_cases-differences, match=differences == 0,
                          differences=differences, stock_uevents=emitted, stock_completions=completions,
                          examples=examples, device_access=False,
                          limitations=["Kernel notifications and completion are modeled. No physical touch is tested."]),
                     indent=2))
    if differences and not args.report_only:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
