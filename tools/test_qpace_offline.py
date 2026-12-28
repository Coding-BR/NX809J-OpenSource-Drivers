#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare QPaCE ARM64 ring operations with synthetic memory and mocked services."""
import argparse
from itertools import product
import json
from pathlib import Path

from unicorn import UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
from unicorn import arm64_const as arm
from test_soc_fan_emulation import Module, MEM, STUB


class Qpace(Module):
    def __init__(self, path):
        super().__init__(path)
        self.node = self.available = False
        self.uc.mem_map(MEM + 0x10000, 0x50000)
        for address, name in ((STUB + 0x8000, "success"), (STUB + 0x8010, "failure")):
            self.names[address] = name
            self.u32(address - 4, 0xcf803770)
            self.u32(address, 0xd65f03c0)
        self.uc.hook_add(UC_HOOK_MEM_WRITE, self.mmio_write,
                         begin=MEM + 0x8000, end=MEM + 0x1bfff)
        self.uc.hook_add(UC_HOOK_MEM_READ, self.status_read,
                         begin=MEM + 0xc000, end=MEM + 0x13fff)

    def mmio_write(self, uc, access, addr, size, value, ctx):
        self.writes.append((addr - MEM, size, value))
        if MEM + 0xc000 <= addr <= MEM + 0x13fff and size == 4 and (addr - MEM) % 4096 == 0:
            self.retry_triggered = True

    def status_read(self, uc, access, addr, size, value, ctx):
        if (addr - MEM - 0xc000) % 0x1000 == 0x18 and self.pending is not None:
            status = self.retry_status if self.retry_triggered else self.status
            self.u32(addr, (15 << 20) if self.pending else status)
            self.pending = max(0, self.pending - 1)

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        if name in ("success", "failure"):
            self.events.append((name, self.x(1), bytes(uc.mem_read(self.x(0), 32)).hex()))
            return
        if name == "panic":
            self.events.append((name,))
            raise RuntimeError("mock panic")
        if name in ("complete", "of_find_node_by_name", "of_device_is_available",
                    "of_node_put"):
            self.events.append((name, self.x(0) if name == "complete" else 0))
            result = {"of_find_node_by_name": MEM + 0x7000 if self.node else 0,
                      "of_device_is_available": int(self.available)}.get(name, 0)
            uc.reg_write(arm.UC_ARM64_REG_X0, result)
            return
        if name in ("wait_for_completion", "try_wait_for_completion", "__const_udelay"):
            self.events.append((name,))
            result = 0
            if name == "__const_udelay":
                self.delay_count += 1
            elif name == "wait_for_completion" or self.delay_count:
                self.wait_round += 1
                if self.wait_round >= self.valid_round:
                    self.u32(self.wait_descriptor + 16, self.wait_cycle << 30)
                self.delay_count = 0
                result = 1
            uc.reg_write(arm.UC_ARM64_REG_X0, result)
            return
        if name not in ("mutex_lock", "mutex_unlock", "pm_stay_awake", "pm_relax",
                        "__init_swait_queue_head",
                        "dev_pm_qos_update_request", "_printk", "log_write_mmio",
                        "log_post_write_mmio", "log_read_mmio", "log_post_read_mmio",
                        "preempt_schedule"):
            raise AssertionError(f"Unexpected service {name}")
        if name in ("pm_stay_awake", "pm_relax", "dev_pm_qos_update_request"):
            self.events.append((name, self.x(1) if name == "dev_pm_qos_update_request" else 0))
        uc.reg_write(arm.UC_ARM64_REG_X0, 0)

    def setup(self, ring, offset, count):
        self.writes, self.events = [], []
        s = self.symbols
        for addr in (MEM + 0x1000, MEM + 0x2000, MEM + 0x3000,
                     MEM + 0x4000, MEM + 0x5000, MEM + 0x6000):
            self.put(addr, bytes(0x1000))
        for addr in (MEM + 0x8000, MEM + 0x9000, MEM + 0xa000, MEM + 0xb000):
            self.put(addr, bytes(0x1000))
        for name in ("kimage_voffset", "memstart_addr"):
            if name in self.externals:
                self.u64(self.externals[name], 0)
        self.u64(s["tr_rings"], MEM + 0x1000)
        self.u64(s["ev_rings"], MEM + 0x2000)
        self.u64(s["qpace_tr_regs"], MEM + 0x8000)
        self.u64(s["qpace_er_regs"], MEM + 0xa000)
        self.u64(s["qpace_urg_regs"], MEM + 0xc000)
        self.u64(s["qpace_dev"], MEM + 0x7000)
        self.u32(s["active_rings"], 1)
        self.put(s["rings_inited_since_activation"], b'\1\1')
        for i in range(2):
            tr = MEM + 0x1000 + i * 32
            base = MEM + 0x3000 + i * 0x1000
            self.u64(tr, base)
            self.u64(tr + 8, base)
            self.u64(tr + 16, base + offset * 32)
            self.u64(tr + 24, count if i == ring else 1)
            er = MEM + 0x2000 + i * 64
            ebase = MEM + 0x5000 + i * 0x1000
            self.u64(er + 32, ebase)
            self.u64(er + 40, ebase + 127 * 32)
            self.u64(er + 48, ebase)
            self.byte(er + 56, 1)
        # Nonzero descriptor fields expose bitfield preservation differences.
        base = MEM + 0x3000 + ring * 0x1000
        self.put(base, bytes((i * 37 + 19) & 255 for i in range(0x1000)))

    def snapshot(self, ring):
        tr = MEM + 0x1000 + ring * 32
        base = MEM + 0x3000 + ring * 0x1000
        return (self.read(tr + 8, 8), self.read(tr + 16, 8),
                self.read(tr + 24, 8), self.read(self.symbols["active_rings"], 4),
                bytes(self.uc.mem_read(base, 0x1000)).hex(),
                list(self.writes), list(self.events))

    def run(self, ring, offset, count, operation, src, dst, size):
        self.setup(ring, offset, count)
        if operation == "copy":
            ret = self.invoke("qpace_queue_copy", ring, src, dst, size)
        else:
            ret = self.invoke("qpace_queue_compress", ring, src, dst)
        result = [ret & 0xffffffff, self.snapshot(ring)]
        result.extend((self.invoke("qpace_trigger_tr", ring) & 0xffffffff,
                       self.snapshot(ring)))
        return result

    def consume(self, ring, start, entries, consume, remaining):
        self.setup(ring, 0, max(1, entries + remaining))
        er = MEM + 0x2000 + ring * 64
        base = MEM + 0x5000 + ring * 0x1000
        self.u64(er + 40, base + ((start - 1) % 128) * 32)
        for index in range(128):
            cycle = int(index >= start)
            self.u32(base + index * 32 + 16, (1 - cycle) << 30)
        for j in range(entries):
            index = (start + j) % 128
            cycle = int(index >= start)
            self.u32(base + index * 32 + 16, (cycle << 30) | ((j % 3) << 20) | (j + 1))
        ret = self.invoke("qpace_consume_er", ring, STUB + 0x8000, STUB + 0x8010, consume)
        tr = MEM + 0x1000 + ring * 32
        return (ret & 0xffffffff, self.read(er + 40, 8), self.read(er + 48, 8),
                self.read(er + 56, 1), self.read(tr + 8, 8), self.read(tr + 24, 8),
                self.read(self.symbols["active_rings"], 4),
                bytes(self.uc.mem_read(MEM + 0x3000 + ring * 0x1000, 4096)).hex(),
                list(self.writes), list(self.events))

    def urgent(self, operation, cpu, code, size, pending, retry_code=None):
        self.setup(0, 0, 1)
        task = MEM + 0x30000
        self.put(task, bytes(0x100))
        self.u32(task + 0x28, cpu)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, task)
        self.status = (code << 20) | size
        self.retry_status = ((code if retry_code is None else retry_code) << 20) | size
        self.retry_triggered = False
        self.pending = pending
        args = (0x123456789abc, 0x987654321000)
        if operation == "decompress":
            args += (size,)
        ret = self.invoke("qpace_urgent_" + operation, *args)
        return (ret & 0xffffffff, self.read(task + 0x10, 4),
                bytes(self.uc.mem_read(MEM + 0xc000 + cpu * 0x1000, 0x40)).hex(),
                list(self.writes))

    def wait(self, ring, start, no_sleep, valid_round):
        self.setup(ring, 0, 1)
        er = MEM + 0x2000 + ring * 64
        base = MEM + 0x5000 + ring * 0x1000
        self.u64(er + 40, base + ((start - 1) % 128) * 32)
        self.wait_descriptor = base + start * 32
        self.wait_cycle = 1
        self.valid_round = valid_round
        self.wait_round = self.delay_count = 0
        self.u32(self.wait_descriptor + 16, 0)
        self.invoke("qpace_wait_for_tr_consumption", ring, no_sleep)
        return self.wait_round, self.read(self.wait_descriptor + 16, 4), list(self.events)

    def initialize(self, ring, hold_reference):
        self.setup(ring, 0, 0)
        self.u32(self.symbols["active_rings"], 0)
        self.put(self.symbols["rings_inited_since_activation"], b"\0\0")
        if hold_reference:
            self.invoke("get_qpace")
        ret = self.invoke("qpace_queue_copy", ring, 0x12345678, 0x98765432, 4096)
        tr = MEM + 0x1000 + ring * 32
        er = MEM + 0x2000 + ring * 64
        return (ret & 0xffffffff, self.read(tr + 8, 8), self.read(tr + 16, 8),
                self.read(tr + 24, 8), self.read(er + 40, 8), self.read(er + 48, 8),
                self.read(er + 56, 1), self.read(self.symbols["active_rings"], 4),
                self.read(self.symbols["rings_inited_since_activation"], 2),
                bytes(self.uc.mem_read(MEM + 0x3000 + ring * 0x1000, 4096)).hex(),
                bytes(self.uc.mem_read(MEM + 0x5000 + ring * 0x1000, 4096)).hex(),
                list(self.writes), list(self.events))

    def interrupt(self, status):
        self.setup(0, 0, 1)
        self.u64(self.symbols["qpace_gen_cmd_regs"], MEM + 0xb000)
        self.u32(MEM + 0xb00c, status)
        try:
            ret = self.invoke("event_or_word_error_interrupt_handler", 1, 0) & 0xffffffff
        except RuntimeError as error:
            if str(error) != "mock panic":
                raise
            ret = "panic"
        return ret, list(self.writes), list(self.events)

    def availability(self, node, available):
        self.setup(0, 0, 1)
        self.node, self.available = node, available
        ret = self.invoke("is_qpace_dev_available") & 0xffffffff
        return ret, list(self.events)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    stock, candidate = Qpace(args.stock), Qpace(args.candidate)
    cases = 0
    for case in product(range(2), (0, 1, 63, 126, 127), (1, 2, 127),
                        ("copy", "compress"), (0, 0x123456789abc),
                        (0x100, 0x987654321000), (0, 4095, 0x123456)):
        a, b = stock.run(*case), candidate.run(*case)
        if a != b:
            raise AssertionError(f"Mismatch {case}: returns {a[0], a[2]} vs {b[0], b[2]}, "
                                 f"writes {a[3][-2:]} vs {b[3][-2:]}")
        cases += 1
    consumed = 0
    for case in product(range(2), (0, 1, 63, 126, 127), (0, 1, 2, 5),
                        (0, 1), (0, 2)):
        a, b = stock.consume(*case), candidate.consume(*case)
        if a != b:
            raise AssertionError(f"Consume mismatch {case}: {a[:7], a[-2:]} vs {b[:7], b[-2:]}")
        consumed += 1
    urgent = 0
    for case in product(("compress", "decompress"), range(8), (0, 1, 2, 3, 5, 14),
                        (0, 1, 4095, 0xfffff), (0, 2)):
        a, b = stock.urgent(*case), candidate.urgent(*case)
        if a != b:
            raise AssertionError(f"Urgent mismatch {case}: {a} vs {b}")
        urgent += 1
    for case in product(("compress", "decompress"), (0, 7), (1, 2, 5), (1, 4095),
                        (0, 2), (0, 1, 3)):
        a, b = stock.urgent(*case), candidate.urgent(*case)
        if a != b:
            raise AssertionError(f"Urgent retry mismatch {case}: {a} vs {b}")
        urgent += 1
    waits = 0
    for case in product(range(2), (0, 1, 63, 127), (0, 1), (1, 2, 4)):
        a, b = stock.wait(*case), candidate.wait(*case)
        if a != b:
            raise AssertionError(f"Wait mismatch {case}: {a} vs {b}")
        waits += 1
    initializations = 0
    for case in product(range(2), (False, True)):
        a, b = stock.initialize(*case), candidate.initialize(*case)
        if a != b:
            raise AssertionError(f"Initialization mismatch {case}: {a[:9], a[-2:]} vs {b[:9], b[-2:]}")
        initializations += 1
    interrupts = 0
    for status in (0, 1, 2, 3, 1 << 30, 1 << 31, (1 << 30) | 1, (1 << 31) | 2):
        a, b = stock.interrupt(status), candidate.interrupt(status)
        if a != b:
            raise AssertionError(f"Interrupt mismatch {status}: {a} vs {b}")
        interrupts += 1
    for case in product((False, True), (False, True)):
        a, b = stock.availability(*case), candidate.availability(*case)
        if a != b:
            raise AssertionError(f"Availability mismatch {case}: {a} vs {b}")
    print(json.dumps({"queue_trigger_cases": cases, "consume_cases": consumed, "match": True,
                      "urgent_cases": urgent, "wait_cases": waits, "initialization_cases": initializations,
                      "interrupt_cases": interrupts, "availability_cases": 4,
                      "scope": "preinitialized rings, mocked services, callbacks and MMIO"}, indent=2))


if __name__ == "__main__":
    main()
