#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare TouchComm report waits with mocked time, IRQ and event services."""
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

TCM, PLATFORM, BUFFER = (MEM+n*0x1000 for n in (8, 9, 10))
IRQ = STUB + 0xe00


class WaitReport(BufferCopy):
    extra_stubs = ("syna_tcm_get_event_data", "msleep", "__stack_chk_fail")

    def __init__(self, path):
        super().__init__(path, 0, "syna_tcm_wait_for_report")
        self.uc.mem_map(TASK, 0x80000)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, TASK)
        put(self.uc, TASK+0x710, "<Q", 0x12345678)
        put(self.uc, IRQ-4, "<II", 0x342e61b1, 0xd65f03c0)
        self.stubs[IRQ] = "enable_irq"
        with path.open("rb") as f:
            symbols = ELFFile(f).get_section_by_name(".symtab")
            selected = (symbols.get_symbol_by_name("syna_tcm_wait_for_report") or [])[0]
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
        elif name in ("mutex_lock", "mutex_unlock", "msleep"):
            self.calls.append((name, x))
        elif name == "enable_irq":
            assert x == PLATFORM
            self.calls.append((name, y & 0xffffffff))
            if not y:
                if self.case["flag_after"] is not None:
                    put(uc, PLATFORM+0x14, "<B", self.case["flag_after"])
                result = self.case["irq_result"]
        elif name == "syna_tcm_get_event_data":
            assert x == TCM and y and z == BUFFER
            event = self.case["events"][min(self.index, len(self.case["events"])-1)]
            self.index += 1
            result, code, length = event
            if code is not None:
                put(uc, y, "<B", code)
            if length is not None:
                put(uc, BUFFER+0xc, "<I", length)
            self.calls.append((name, event))
        else:
            raise ValueError("Unexpected service " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run_case(self, case):
        uc = self.uc
        self.case, self.calls, self.index = case, [], 0
        uc.mem_write(TCM, bytes(0x3000))
        put(uc, TCM+9, "<B", case["mode"])
        put(uc, TCM+0x48, "<Q", PLATFORM if case.get("transport", True) else 0)
        put(uc, PLATFORM+0x14, "<B", case["flags"])
        put(uc, PLATFORM+0x38, "<Q", IRQ if case["callback"] else 0)
        put(uc, BUFFER+0xc, "<I", case["initial_length"])
        for reg, value in ((arm.UC_ARM64_REG_X0, TCM if case["present"] else 0),
                           (arm.UC_ARM64_REG_X1, 18), (arm.UC_ARM64_REG_X2, BUFFER if case["buffer"] else 0),
                           (arm.UC_ARM64_REG_X3, case["interval"] & 0xffffffff),
                           (arm.UC_ARM64_REG_X4, case["timeout"]), (arm.UC_ARM64_REG_X30, STOP),
                           (arm.UC_ARM64_REG_SP, STACK+0xfff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.start, STOP, count=10000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Report wait did not return")
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                bytes(uc.mem_read(PLATFORM+0x14, 1)), bytes(uc.mem_read(BUFFER+0xc, 4)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = (WaitReport(path) for path in (a.stock, a.candidate))
    count = failed = 0
    examples = []
    sequences = (((0, 18, 1),), ((-5, None, None),), ((0, 7, 0),),
                 ((0, 7, 1), (0, 18, 1)), ((-5, 18, 1), (0, 18, 1)),
                 ((0, 18, 0), (0, 18, 1)))
    for present, buf, mode, flags, callback, irq_result, interval, timeout, events in itertools.product(
            (False, True), (False, True), (0, 1, 2), (0, 1, 2, 3), (False, True),
            (0, 1, -5), (-1, 0, 1, 3), (0, 1, 5), sequences):
        if interval == 0 and timeout > 0 and not any(r >= 0 and c == 18 and n for r, c, n in events[:1]):
            continue  # Stock can spin indefinitely without elapsed time.
        for flag_after in (None, 0) if flags == 1 and callback else (None,):
            case = dict(present=present, buffer=buf, mode=mode, flags=flags, callback=callback,
                        irq_result=irq_result, interval=interval, timeout=timeout, events=events,
                        flag_after=flag_after, initial_length=0)
            old, new = stock.run_case(case), candidate.run_case(case)
            count += 1
            if old != new:
                failed += 1
                if len(examples) < 5:
                    examples.append(dict(case=case, stock=str(old), candidate=str(new)))
    # A null transport would be dereferenced by stock. Check the guard only
    # on the candidate without executing the invalid original path.
    case = dict(present=True, buffer=True, mode=1, transport=False, flags=0,
                callback=False, irq_result=0, interval=1, timeout=1,
                events=((0, 18, 1),), flag_after=None, initial_length=0)
    result, calls, _, _ = candidate.run_case(case)
    assert result == 0xffffff0f and calls == []
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-failed, match=not failed, examples=examples,
                          null_transport_safety_cases=1,
                          device_access=False, scope="Mocked IRQ, sleeps and events. Zero intervals without a first match are excluded because stock may spin."),
                     indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
