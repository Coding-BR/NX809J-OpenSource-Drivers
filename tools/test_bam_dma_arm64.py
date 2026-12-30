#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare BAM DMA control paths with mocked PM and MMIO services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from unicorn import UC_HOOK_CODE
from test_soc_fan_emulation import Module, MEM, MASK, arm

MMIO = 0x7000000


class BamModule(Module):
    def __init__(self, path):
        super().__init__(path, large_sections=True)
        self.uc.mem_map(MMIO, 0x100000)
        self.touched = set()
        for name in ("__ftrace_dbg", "readl_relaxed", "writel_relaxed"):
            addr = self.symbols[name]
            self.uc.hook_add(UC_HOOK_CODE, self.internal, name, begin=addr, end=addr)

    def internal(self, uc, pc, size, name):
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name == "__ftrace_dbg":
            self.events.append(("trace", self.string(b).decode(), self.string(c).decode(), d & 0xffffffff))
        elif name == "readl_relaxed":
            assert MMIO <= a < MMIO + 0x100000
            result = self.read(a, 4)
            self.events.append(("read", a - MMIO, result))
        elif name == "writel_relaxed":
            assert MMIO <= b < MMIO + 0x100000
            self.u32(b, a)
            self.touched.add(b)
            self.events.append(("write", b - MMIO, a & 0xffffffff))
        else:
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name == "ipc_log_string":
            self.events.append(("ipc", self.string(b).decode(), self.string(c).decode(), d & 0xffffffff))
        elif name == "__pm_runtime_resume":
            assert a == MEM + 0x3000 and b == 4
            self.u32(a + 0x1e0, self.read(a + 0x1e0, 4) + 1)
            self.events.append(("resume", self.case["pm_result"]))
            result = self.case["pm_result"]
        elif name == "__pm_runtime_suspend":
            assert a == MEM + 0x3000 and b == 0xd
            assert self.read(a + 0x1e0, 4) > 0
            self.u32(a + 0x1e0, self.read(a + 0x1e0, 4) - 1)
            self.events.append(("put_autosuspend",))
        elif name == "ktime_get_mono_fast_ns":
            result = 1234567
        elif name == "_raw_spin_lock_irqsave":
            assert a == MEM + 0x10a0 and not self.locked
            self.locked = True
            result = 0x1234
        elif name == "_raw_spin_unlock_irqrestore":
            assert a == MEM + 0x10a0 and b == 0x1234 and self.locked
            self.locked = False
        elif name == "__stack_chk_fail":
            raise AssertionError("Stack canary failed")
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def scenario(self, case):
        self.case, self.events, self.locked = case, [], False
        self.put(MEM, bytes(0x10000))
        for addr in self.touched:
            self.u32(addr, 0)
        self.touched.clear()
        chan, bdev, dev = (MEM + x for x in (0x1000, 0x2000, 0x3000))
        self.u64(chan + 0x100, bdev)
        self.u32(chan + 0x108, case["channel"])
        self.u32(chan + 0x170, case["paused"])
        self.u64(bdev, MMIO)
        self.u64(bdev + 8, dev)
        self.u32(bdev + 0x1a8, case["ee"])
        self.u64(bdev + 0x1b8, self.symbols[case["layout"]])
        self.u64(bdev + 0x218, MEM + 0x5000 if case["logging"] else 0)
        self.u32(dev + 0x1e0, case["usage"])
        self.u64(dev + 0x208, 99)
        self.put(MEM + 0x8000, bytes(range(72)))
        # An empty issued list, or a single descriptor for the start failure path.
        head = chan + 0xc8
        self.u64(head, MEM + 0x9000 if case["pending"] else head)
        self.u64(head + 8, MEM + 0x9000 if case["pending"] else head)
        if case["operation"] == "irq":
            layout = self.symbols[case["layout"]]
            for index, value in ((11, case["irq_status"]), (7, 0x12)):
                base, pipe, event, ee_mult = (self.read(layout + index * 16 + off, 4)
                                              for off in (0, 4, 8, 12))
                addr = MMIO + base + ee_mult * case["ee"]
                self.u32(addr, value)
                self.touched.add(addr)
            ret = self.invoke("bam_dma_irq", 7, bdev)
        elif case["operation"] == "config":
            ret = self.invoke("bam_slave_config", chan, MEM + 0x8000)
        elif case["operation"] == "start":
            self.invoke("bam_start_dma", chan)
            ret = None
        else:
            ret = self.invoke("bam_" + case["operation"], chan)
        assert not self.locked
        return (None if ret is None else ret & 0xffffffff,
                self.read(chan + 0x170, 4), self.read(chan + 0x174, 4),
                bytes(self.uc.mem_read(chan + 0x110, 72)).hex(),
                self.read(dev + 0x1e0, 4), self.read(dev + 0x208, 8),
                sorted((addr - MMIO, self.read(addr, 4)) for addr in self.touched), list(self.events))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    p.add_argument("--balanced-pm", action="store_true",
                   help="Compare the optional runtime-PM correction with stock")
    args = p.parse_args()
    stock, candidate = BamModule(args.stock), BamModule(args.candidate)
    cases = corrected = 0
    for operation, pm, channel, ee, layout, paused, logging, usage, pending in itertools.product(
            ("pause", "resume", "config", "free_chan", "start"), (0, 1, -5, -11),
            (0, 1, 3), (0, 2), ("bam_v1_3_reg_info", "bam_v1_4_reg_info", "bam_v1_7_reg_info"),
            (0, 1), (False, True), (0, 3), (False, True)):
        # Successful free/start execute hardware and descriptor management outside this scope.
        if operation == "free_chan" and pm >= 0 or operation == "start" and pending and pm >= 0:
            continue
        case = dict(operation=operation, pm_result=pm, channel=channel, ee=ee, layout=layout,
                    paused=paused, logging=logging, usage=usage, pending=pending)
        left, right = stock.scenario(case), candidate.scenario(case)
        if args.balanced_pm and operation != "config" and pm < 0 and (operation != "start" or pending):
            assert left[:4] == right[:4] and left[5:] == right[5:], (case, left[:6], right[:6])
            assert left[4] == usage + 1 and right[4] == usage, (case, left[4], right[4])
            corrected += 1
        else:
            assert left == right, (case, left[:6], right[:6], left[-1], right[-1])
        cases += 1
    irq_cases = 0
    for pm, ee, layout, irq_status, usage, logging in itertools.product(
            (0, 1, -5, -11), (0, 2), ("bam_v1_3_reg_info", "bam_v1_4_reg_info", "bam_v1_7_reg_info"),
            (0, 0x80000000), (0, 3), (False, True)):
        case = dict(operation="irq", pm_result=pm, channel=0, ee=ee, layout=layout,
                    paused=0, logging=logging, usage=usage, pending=False, irq_status=irq_status)
        left, right = stock.scenario(case), candidate.scenario(case)
        if args.balanced_pm and pm < 0:
            assert left[:4] == right[:4] and left[5:] == right[5:], (case, left, right)
            assert left[4] == usage + 1 and right[4] == usage
            corrected += 1
        else:
            assert left == right, (case, left, right)
        assert right[0] == (0 if pm < 0 else 1), (case, right[0])
        irq_cases += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          control_cases=cases, irq_cases=irq_cases, cases=cases + irq_cases,
                          corrected_pm_failure_references=corrected,
                          unexpected_differences=0,
                          limitations=["PM, MMIO, trace and spinlocks are mocked",
                                       "Free and pending-start success paths are outside this test",
                                       "No physical DMA or concurrent execution"]), indent=2))


if __name__ == "__main__":
    main()
