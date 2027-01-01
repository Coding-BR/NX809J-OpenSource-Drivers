#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare TouchComm rezero, normal sensing and unexpected-reset paths."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_INTR
from test_zte_tpd_gestures import Touch, TEXT, STACK, STUB, STOP, arm

TCM, PLATFORM, SYN, HW, CONTEXT, QUEUE = (0xb00000 + n for n in (0, 0x3000, 0x4000, 0x7000, 0x8000, 0xa000))
WRITE, SLEEP, GESTURE = (STUB + n for n in (0x800, 0x900, 0xc00))
WRITE_TYPE = 0x24203a8e


class Protocol(Touch):
    functions = ("syna_tcm_rezero", "syna_dev_enter_normal_sensing", "syna_dev_process_unexpected_reset")
    services = dict.fromkeys(("_printk", "queue_work_on", "syna_tcm_sleep",
                              "syna_dev_enable_lowpwr_gesture", "msleep", "__stack_chk_fail"), 0)

    def __init__(self, path):
        super().__init__(path)
        uc = self.uc
        uc.mem_map(TCM, 0x10000)
        for addr, prefix in ((WRITE, WRITE_TYPE), (SLEEP, 0), (GESTURE, 0)):
            self.stubs[addr] = {WRITE: "write", SLEEP: "sleep", GESTURE: "gesture"}[addr]
            uc.mem_write(addr-4, struct.pack("<II", prefix, 0xd65f03c0))
        uc.hook_add(UC_HOOK_INTR, self.interrupt)
        # The stock gesture call can be a direct branch without a relocation.
        with path.open("rb") as f:
            elf = ELFFile(f)
            symbols = elf.get_section_by_name(".symtab")
            targets = {}
            for name, stub in (("syna_tcm_sleep", SLEEP), ("syna_dev_enable_lowpwr_gesture", GESTURE)):
                sym, = symbols.get_symbol_by_name(name)
                targets[TEXT + sym["st_value"]] = stub
            for start, size in self.fn.values():
                for pc in range(start, start+size, 4):
                    word, = struct.unpack("<I", uc.mem_read(pc, 4))
                    if word & 0xfc000000 != 0x94000000:
                        continue
                    delta = word & 0x03ffffff
                    if delta & 0x02000000:
                        delta -= 0x04000000
                    target = pc + 4*delta
                    if target in targets:
                        uc.mem_write(pc, struct.pack("<I", 0x94000000 | (((targets[target]-pc) >> 2) & 0x03ffffff)))

    def x(self, i):
        return self.uc.reg_read(arm.UC_ARM64_REG_X0 + i)

    def interrupt(self, uc, number, context):
        pc = uc.reg_read(arm.UC_ARM64_REG_PC)
        word, = struct.unpack("<I", uc.mem_read(pc, 4))
        immediate = (word >> 5) & 0xffff
        assert number == 7 and word & 0xffe0001f == 0xd4200000 and immediate in (0x8228, 0x8229)
        self.trap = (immediate, self.x(immediate & 31) == WRITE, self.x(17) & 0xffffffff)
        uc.emu_stop()

    def service(self, uc, pc, size, context):
        name = self.stubs[pc]
        args = tuple(self.x(i) for i in range(6))
        result = 0
        if name == "write":
            self.events.append((name, *args))
            result = self.results[0]
        elif name in ("syna_tcm_sleep", "sleep", "syna_dev_enable_lowpwr_gesture", "gesture"):
            name = "sleep" if name in ("syna_tcm_sleep", "sleep") else "gesture"
            self.events.append((name, *args[:3]))
            result = self.results[0 if name == "sleep" else 1]
        elif name == "msleep":
            self.events.append((name, args[0]))
        elif name == "queue_work_on":
            self.events.append((name, *args[:3]))
            result = self.results[0]
        elif name == "__stack_chk_fail":
            raise AssertionError("Stack check failed")
        elif name != "_printk":
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def put(self, addr, fmt, *values):
        self.uc.mem_write(addr, struct.pack(fmt, *values))

    def run(self, name, case):
        uc = self.uc
        self.events, self.trap = [], None
        uc.mem_write(TCM, bytes(0x10000))
        uc.mem_write(STACK + 0x1000 + 1808, struct.pack("<Q", 0x123456789abcdef0))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK + 0x1000)
        regs = [0, 0, 0, 0]
        if name == "syna_tcm_rezero":
            null, mode, flags, delay, timing, ret, valid = case
            self.results = (ret, 0)
            self.put(TCM + 9, "<B", mode)
            self.put(TCM + 0x48, "<Q", PLATFORM)
            self.put(PLATFORM + 0x14, "<B", flags)
            self.put(TCM + 0x20c, "<I", timing)
            self.put(TCM + 0x398, "<Q", WRITE)
            self.put(WRITE-4, "<II", WRITE_TYPE ^ (not valid), 0xd65f03c0)
            regs[:2] = [0 if null else TCM, delay]
        elif name == "syna_dev_enter_normal_sensing":
            irq, enabled, available, sleep, gesture, timing = case
            self.results = (sleep, gesture)
            self.put(SYN, "<Q", TCM)
            self.put(SYN + 0x270, "<Q", HW)
            self.put(SYN + 0x581, "<B", available)
            self.put(HW + 0xb8, "<iB", irq, enabled)
            self.put(TCM + 0x20c, "<I", timing)
            regs[0] = SYN
        else:
            null, ready, queue, pending, ret = case
            self.results = (ret, 0)
            self.put(SYN + 0x57c, "<I", ready)
            self.put(SYN + 0x548, "<Q", QUEUE if queue else 0)
            self.put(SYN + 0x520, "<I", pending)
            regs[3] = 0 if null else SYN
        for i, value in enumerate(regs):
            uc.reg_write(arm.UC_ARM64_REG_X0 + i, value)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
        uc.emu_start(self.fn[name][0], STOP, count=5000)
        assert self.trap or uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (None if self.trap else self.x(0) & 0xffffffff, tuple(self.events), self.trap,
                bytes(uc.mem_read(SYN, 0x600)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--report-only", action="store_true")
    a = p.parse_args()
    stock, candidate = (Protocol(path) for path in (a.stock, a.candidate))
    cases = {
        "syna_tcm_rezero": itertools.product((False, True), (0, 1, 2), (0, 1, 2, 3),
                                              (0, 1, 20), (0, 10), (0, -5, 2), (False, True)),
        "syna_dev_enter_normal_sensing": itertools.product((0, 1, -1), (0, 1, 2, 3), (0, 1, 2),
                                                            (0, -5), (0, -6), (0, 10)),
        "syna_dev_process_unexpected_reset": itertools.product((False, True), (0, 1, 2), (False, True),
                                                                (0, 1), (0, 1)),
    }
    count = traps = calls = 0
    differences = []
    for name, inputs in cases.items():
        for case in inputs:
            x, y = stock.run(name, case), candidate.run(name, case)
            if name == "syna_tcm_rezero":
                null, mode, flags, delay, timing, ret, valid = case
                if null or mode != 1:
                    assert x[:3] == ((-241) & 0xffffffff, (), None)
                elif not valid:
                    assert x[:3] == (None, (), (0x8228, True, WRITE_TYPE))
                else:
                    actual_delay = delay if delay or flags & 1 else timing
                    assert x[:3] == (ret & 0xffffffff if ret < 0 else 0,
                                     (("write", TCM, 39, 0, 0, 0, actual_delay),), None)
            elif name == "syna_dev_enter_normal_sensing":
                irq, enabled, available, sleep, gesture, timing = case
                delay = 0 if irq and enabled & 1 else timing
                events = [("sleep", TCM, 0, delay)]
                ret = sleep if sleep < 0 else 0
                if sleep >= 0 and available == 1:
                    events.append(("gesture", SYN, 0, delay))
                    ret = gesture if gesture < 0 else 0
                    if gesture >= 0:
                        events.append(("msleep", 100))
                assert x[:3] == (ret & 0xffffffff, tuple(events), None)
            else:
                null, ready, queue, pending, ret = case
                expected = -22 if null or (ready == 1 and not queue) else 0
                events = (("queue_work_on", 32, QUEUE, SYN + 0x528),) if not null and ready == 1 and queue and not pending else ()
                assert x[:3] == (expected & 0xffffffff, events, None)
            if x != y:
                differences.append(dict(function=name, case=case, stock=x[:3], candidate=y[:3]))
            count += 1
            traps += bool(x[2])
            calls += len(x[1])
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-len(differences), match=not differences,
                          differences=len(differences), examples=differences[:6], cfi_trap_cases=traps,
                          modeled_calls=calls, device_access=False,
                          scope="Rezero, normal sensing and reset notification with modeled transport and workqueues."), indent=2))
    if differences and not a.report_only:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
