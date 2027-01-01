#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare BAM descriptor start and release paths with modeled DMA services."""
import argparse
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_bam_dma_arm64 import BamModule, MMIO
from test_soc_fan_emulation import MEM, MASK, arm
from verify_bam_dma_descriptor_layout import verify

CHAN, BDEV, DEV, RESOURCE = (MEM + x for x in (0x1000, 0x2000, 0x3000, 0x4000))
FIFO = 0x7200000
VD_NODE, ASYNC_NODE, TX_FLAGS = 0x98, 0xc0, 4
VLISTS = (0xa8, 0xb8, 0xc8, 0xd8, 0xe8)


class DescriptorModule(BamModule):
    def __init__(self, path):
        super().__init__(path)
        self.uc.mem_map(FIFO, 0x10000)

    def links(self, head, nodes=()):
        nodes = (head, *nodes)
        for i, node in enumerate(nodes):
            self.u64(node, nodes[(i + 1) % len(nodes)])
            self.u64(node + 8, nodes[(i - 1) % len(nodes)])

    def walk(self, head):
        node, result = self.read(head, 8), []
        while node != head:
            if len(result) >= 8 or node in result or not MEM <= node < MEM + 0x10000:
                raise AssertionError(("Invalid modeled list", hex(head), hex(node), result))
            result.append(node)
            node = self.read(node, 8)
        return result

    def u16(self, addr, value):
        self.put(addr, struct.pack("<H", value & 0xffff))

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        if name == "memcpy":
            assert 0 <= c <= 0x8000
            self.put(a, bytes(uc.mem_read(b, c)))
            self.events.append(("copy", a, b, c))
            result = a
        elif name == "__list_del_entry_valid_or_report":
            assert self.read(self.read(a, 8) + 8, 8) == a
            assert self.read(self.read(a + 8, 8), 8) == a
            self.events.append(("list_del", a))
            result = 1
        elif name == "__list_add_valid_or_report":
            assert a != b and a != c and self.read(b, 8) == c and self.read(c + 8, 8) == b
            self.events.append(("list_add", a))
            result = 1
        elif name == "vchan_dma_desc_free_list":
            assert a == CHAN and not self.locked
            nodes = self.walk(b)
            flags = tuple(self.read(node - VD_NODE + TX_FLAGS, 4) for node in nodes)
            assert all(not flag & 0x40 for flag in flags)
            self.events.append(("free_virtual", flags))
            self.links(b)
            result = 0
        elif name == "dma_free_attrs":
            self.events.append(("free_dma", a, b, c, d, self.x(4)))
            result = 0
        elif name == "_dev_err":
            self.events.append(("error", self.string(b)))
            result = 0
        else:
            return super().service(uc, pc, size, ctx)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def setup(self, case):
        self.case, self.events, self.locked = case, [], False
        self.put(MEM, bytes(0x10000))
        self.put(FIFO, bytes(0x8008))
        for addr in self.touched:
            self.u32(addr, 0)
        self.touched.clear()
        self.u64(CHAN + 0x100, BDEV)
        self.u32(CHAN + 0x108, 1)
        self.u64(CHAN + 0x158, FIFO + case.get("unaligned", 0))
        self.u64(CHAN + 0x160, 0x12345003)
        self.u16(CHAN + 0x168, case.get("head", 0))
        self.u16(CHAN + 0x16a, case.get("tail", 0))
        self.u32(CHAN + 0x16c, case.get("initialized", 1))
        self.u32(CHAN + 0x174, 1)
        self.u32(CHAN + 0x110 + 0x20, 4)
        self.u32(CHAN + 0x110 + 0x24, 8)
        self.u64(BDEV, MMIO)
        self.u64(BDEV + 8, DEV)
        self.u32(BDEV + 0x1a8, 0)
        self.byte(BDEV + 0x1ac, case.get("controlled", 0))
        self.byte(BDEV + 0x1ad, case.get("powered", 0))
        self.u32(BDEV + 0x1b0, case.get("active", 1))
        self.u64(BDEV + 0x1b8, self.symbols["bam_v1_3_reg_info"])
        self.u64(BDEV + 0x218, MEM + 0x4800 if case.get("logging") else 0)
        self.u64(BDEV + 0x1f8, RESOURCE)
        self.u64(BDEV + 0x200, MEM + 0x4100)
        self.u64(BDEV + 0x208, MEM + 0x4200)
        self.u32(BDEV + 0x210, 0x87650000)
        self.byte(BDEV + 0x214, case["remote"])
        self.u64(RESOURCE, 0x11110000)
        self.u32(DEV + 0x1e0, 2)
        self.u64(DEV + 0x208, 99)
        for off in VLISTS:
            self.links(CHAN + off)
        self.links(CHAN + 0x178)

    def snapshot(self, descriptors):
        return (self.read(CHAN + 0x168, 2), self.read(CHAN + 0x16a, 2),
                self.read(CHAN + 0x16c, 4), self.read(CHAN + 0x174, 4),
                self.read(CHAN + 0x158, 8), self.read(CHAN + 0x160, 8),
                self.read(BDEV + 0x1b0, 4), self.read(BDEV + 0x200, 8),
                self.read(RESOURCE, 8), self.read(DEV + 0x1e0, 4), self.read(DEV + 0x208, 8),
                tuple(self.walk(CHAN + off) for off in VLISTS),
                tuple(self.walk(CHAN + 0x178)),
                tuple(bytes(self.uc.mem_read(addr, size)).hex() for addr, size in descriptors),
                hashlib.sha256(bytes(self.uc.mem_read(FIFO, 0x8008))).hexdigest(),
                sorted((addr - MMIO, self.read(addr, 4)) for addr in self.touched), list(self.events))

    def free(self, case):
        self.setup(case)
        descriptors = []
        for i, off in enumerate(VLISTS):
            if case["mask"] & (1 << i):
                desc = MEM + 0x5000 + i * 0x200
                self.u32(desc + TX_FLAGS, 0x41)
                self.links(CHAN + off, (desc + VD_NODE,))
                descriptors.append((desc, 0xe0))
        if case["busy"]:
            self.links(CHAN + 0x178, (MEM + 0x7000,))
        self.invoke("bam_free_chan", CHAN)
        assert not self.locked
        return self.snapshot(descriptors)

    def start(self, case):
        self.setup(case)
        descriptors, nodes = [], []
        for i, count in enumerate(case["counts"]):
            desc = MEM + 0x5000 + i * 0x1000
            descriptors.append((desc, 0xe0 + count * 8))
            nodes.append(desc + VD_NODE)
            self.u32(desc + 0xa8, count)
            self.u16(desc + 0xb0, case["flags"])
            self.u64(desc + 0xb8, desc + 0xe0)
            self.u32(desc + 0xd0, case["direction"])
            self.u64(desc + 0x28, int(case["callback"]))
            for j in range(count):
                self.put(desc + 0xe0 + j * 8, struct.pack("<IHH", 0x10000 + i * 0x1000 + j * 8, 8, 0))
        self.links(CHAN + 0xc8, nodes)
        self.invoke("bam_start_dma", CHAN)
        assert not self.locked
        return self.snapshot(descriptors)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "layout"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    layout = verify(a.layout)
    stock, candidate = (DescriptorModule(path) for path in (a.stock, a.candidate))
    free_cases = start_cases = 0
    coverage = Counter()
    for pm, remote, powered, active, busy, mask in itertools.product(
            (-5, 0, 1), (False, True), (False, True), (1, 2), (False, True), (0, 1, 4, 31)):
        case = dict(pm_result=pm, remote=remote, powered=powered, active=active, busy=busy, mask=mask)
        x, y = stock.free(case), candidate.free(case)
        if x != y:
            raise AssertionError(("free", case, x, y))
        names = [event[0] for event in x[-1]]
        if pm >= 0:
            assert "free_virtual" in names
            if busy:
                assert "error" in names and "free_dma" not in names
                coverage["busy_release"] += 1
            else:
                assert ("free_dma" in names) == (not remote)
                assert x[4] == 0 and x[5] == 0 and x[6] == active - 1
                coverage["remote_release" if remote else "dma_release"] += 1
        else:
            assert "free_virtual" not in names
            coverage["release_pm_failure"] += 1
        free_cases += 1
    for pm, remote, initialized, controlled, position, counts, flags, callback, direction in itertools.product(
            (-5, 0, 1), (False, True), (False, True), (False, True), range(5),
            ((), (1,), (3,), (7, 2), (35,)), (0x2000, 0x4000), (False, True), (1, 2)):
        size = 32 if remote else 4096
        head, tail = ((0, 0), (2, size - 2), (0, size - 1), (4, 0), (10, 8))[position]
        case = dict(pm_result=pm, remote=remote, initialized=initialized, controlled=controlled,
                    head=head, tail=tail, counts=counts, flags=flags, callback=callback,
                    direction=direction, unaligned=1)
        x, y = stock.start(case), candidate.start(case)
        if x != y:
            raise AssertionError(("start", case, x[:13], y[:13], x[-2:], y[-2:]))
        names = [event[0] for event in x[-1]]
        copies = [event for event in x[-1] if event[0] == "copy"]
        if copies:
            coverage["descriptor_copy"] += 1
            if any(right[1] < left[1] for left, right in zip(copies, copies[1:])):
                coverage["fifo_wrap"] += 1
            if len(x[12]) > 1:
                coverage["multiple_descriptors"] += 1
            if any(0 < int.from_bytes(bytes.fromhex(blob)[0xac:0xb0], "little") <
                   int.from_bytes(bytes.fromhex(blob)[0xa8:0xac], "little") for blob in x[13]):
                coverage["partial_descriptor"] += 1
        elif counts and pm >= 0:
            coverage["full_fifo"] += 1
        start_cases += 1
    required = {"busy_release", "remote_release", "dma_release", "release_pm_failure",
                "descriptor_copy", "fifo_wrap", "multiple_descriptors", "partial_descriptor", "full_fifo"}
    assert required <= coverage.keys(), coverage
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          free_cases=free_cases, start_cases=start_cases, cases=free_cases+start_cases,
                          differences=0, layout_constants=len(layout), coverage=dict(coverage), device_access=False,
                          limitations=["DMA, MMIO, locks, runtime PM and descriptor release are modeled.",
                                       "No physical transfer, concurrent execution or hardware timing is tested."]),
                     indent=2))


if __name__ == "__main__":
    main()
