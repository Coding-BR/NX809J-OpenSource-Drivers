#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare QPaCE platform lifecycle using synthetic kernel and hardware services."""
import argparse
import hashlib
import json
from pathlib import Path

from unicorn import UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
from unicorn import arm64_const as arm

from test_soc_fan_emulation import Module, MEM, MASK

MMIO = MEM + 0x10000
HEAP = MEM + 0xb0000
PAGES = MEM + 0xc0000
DATA = MEM + 0xe0000
# ARM64 vmemmap conversion in this target build, used only for synthetic pages.
VMEMMAP_BASE = 0x00ffffd000000000


class Lifecycle(Module):
    def __init__(self, path, failure):
        self.external_data = {name: DATA + i * 0x1000 for i, name in enumerate(
            ("kimage_voffset", "memstart_addr", "kasan_flag_enabled", "kmalloc_caches",
             "mem_alloc_profiling_key"))}
        super().__init__(path)
        self.uc.mem_map(MEM + 0x10000, 0xe0000)
        self.failure = failure
        self.events, self.writes = [], []
        self.maps = self.heaps = self.pages = self.irqs = 0
        self.page_ids = {}
        self.running = False
        self.uc.hook_add(UC_HOOK_MEM_WRITE, self.mmio_write, begin=MMIO, end=MMIO + 0x8ffff)
        self.uc.hook_add(UC_HOOK_MEM_READ, self.mmio_read, begin=MMIO + 0x10000,
                         end=MMIO + 0x10007)

    def mmio_write(self, uc, access, addr, size, value, ctx):
        self.writes.append((addr - MMIO, size, value))
        if addr == MMIO + 0x10000:
            self.running = bool(value)

    def mmio_read(self, uc, access, addr, size, value, ctx):
        if addr == MMIO + 0x10004:
            self.u32(addr, int(self.running and self.failure != "ready"))

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c = (self.x(i) for i in range(3))
        result = 0
        if name in ("_printk", "_dev_err", "log_write_mmio", "log_post_write_mmio",
                    "log_read_mmio", "log_post_read_mmio", "__const_udelay"):
            pass
        elif name == "platform_get_irq":
            self.events.append((name, b))
            result = -22 if self.failure == f"irq_lookup{b}" else 40 + b
        elif name == "devm_request_threaded_irq":
            self.irqs += 1
            self.events.append((name, b, self.string(self.x(5)).decode()))
            result = -16 if self.failure == f"irq_request{self.irqs}" else 0
        elif name == "devm_ioremap":
            self.maps += 1
            self.events.append((name, self.maps, c))
            result = 0 if self.failure == f"map{self.maps}" else MMIO + (self.maps - 1) * 0x10000
        elif name == "devm_of_icc_get":
            self.events.append((name,))
            result = 0 if self.failure == "icc_null" else (-517 if self.failure == "icc_defer" else DATA + 0x8000)
        elif name == "device_set_wakeup_capable":
            self.events.append((name, b & 0xffffffff))
        elif name in ("device_wakeup_enable", "device_wakeup_disable"):
            self.events.append((name,))
            result = -5 if self.failure == "wakeup" and name == "device_wakeup_enable" else 0
        elif name == "get_cpu_device":
            self.events.append((name, a & 0xffffffff))
            result = DATA + 0x9000
        elif name == "dev_pm_qos_add_request":
            self.events.append((name,))
            result = -5 if self.failure == "qos" else 0
        elif name == "dev_pm_qos_remove_request":
            self.events.append((name,))
        elif name == "icc_set_tag":
            self.events.append((name, b & 0xffffffff))
        elif name == "icc_set_bw":
            self.events.append((name, b, c))
            result = -5 if self.failure == "bandwidth" and c else 0
        elif name == "__kmalloc_cache_noprof":
            self.heaps += 1
            self.events.append((name, self.heaps))
            if self.failure != f"heap{self.heaps}":
                result = HEAP + self.heaps * 0x1000
                self.put(result, bytes(0x1000))
        elif name == "__alloc_pages_noprof":
            self.pages += 1
            self.events.append((name, self.pages))
            if self.failure != f"page{self.pages}":
                address = PAGES + self.pages * 0x2000
                # page_to_virt restores the ARM64 kernel's top-byte tag.
                self.uc.mem_map(address | 0xff00000000000000, 0x1000)
                result = ((address - VMEMMAP_BASE) & MASK) >> 6
                self.page_ids[result & 0xffffffff] = self.pages
        elif name == "__free_pages":
            page = self.page_ids.get(a & 0xffffffff)
            assert page is not None, "free of an untracked synthetic page"
            self.events.append((name, page, b & 0xffffffff))
        elif name == "kfree":
            self.events.append((name, (a - HEAP) // 0x1000))
        elif name == "__init_swait_queue_head":
            self.events.append((name,))
        elif name == "of_find_node_by_name":
            self.events.append((name, self.string(b).decode()))
            result = 0 if self.failure == "node_missing" else DATA + 0xa000
        elif name == "of_device_is_available":
            self.events.append((name,))
            result = int(self.failure != "node_disabled")
        elif name == "of_node_put":
            self.events.append((name,))
        elif name == "__platform_driver_register":
            self.events.append((name,))
            result = -5 if self.failure == "register" else 0
        elif name == "platform_driver_unregister":
            self.events.append((name,))
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def run(self):
        ret = self.invoke("qpace_probe", MEM + 0x1000) & 0xffffffff
        buffers = [hashlib.sha256(self.uc.mem_read((PAGES + i * 0x2000) |
                    0xff00000000000000, 0x1000)).hexdigest()
                   for i in range(1, self.pages + 1) if i != self.pages or self.failure != f"page{i}"]
        probe = (ret, self.events[:], self.writes[:], self.running, buffers,
                 self.read(self.symbols["qpace_dev"], 8))
        if ret:
            return probe, None
        self.events, self.writes = [], []
        self.invoke("qpace_remove", MEM + 0x1000)
        return probe, (self.events[:], self.writes[:], self.running)

    def module_lifecycle(self):
        available = self.invoke("is_qpace_dev_available") & 0xff
        events = self.events[:]
        self.events = []
        ret = self.invoke("init_module") & 0xffffffff
        if not ret:
            self.invoke("cleanup_module")
        return available, events, ret, self.events[:]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    cases = ([None, "wakeup", "icc_null", "icc_defer", "qos", "bandwidth", "ready"] +
             [f"irq_lookup{i}" for i in range(2)] + [f"irq_request{i}" for i in (1, 2)] +
             [f"map{i}" for i in range(1, 10)] + [f"heap{i}" for i in (1, 2)] +
             [f"page{i}" for i in range(1, 5)])
    mismatches, examples = 0, []
    for failure in cases:
        left, right = (Lifecycle(path, failure).run() for path in (args.stock, args.candidate))
        assert (left[0][0] == 0) == (failure is None), (failure, left[0][0])
        if failure is None:
            assert left[1] is not None and not left[1][2]
        if left != right:
            mismatches += 1
            if len(examples) < 5:
                examples.append(dict(case=failure, stock=repr(left), candidate=repr(right)))
    module_cases = (None, "node_missing", "node_disabled", "register")
    for failure in module_cases:
        left, right = (Lifecycle(path, failure).module_lifecycle()
                       for path in (args.stock, args.candidate))
        if left != right:
            mismatches += 1
            if len(examples) < 5:
                examples.append(dict(case=failure, stock=repr(left), candidate=repr(right)))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          probe_cases=len(cases), module_cases=len(module_cases),
                          cases=len(cases) + len(module_cases), mismatch_count=mismatches, examples=examples,
                          limitations=["MMIO, allocation, IRQ, power and interconnect are simulated",
                                       "No real DMA, concurrent requests or hardware is exercised"]),
                     indent=2))
    if mismatches:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
