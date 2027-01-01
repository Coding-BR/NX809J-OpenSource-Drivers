#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare BAM channel allocation and scatterlist preparation with modeled services."""
import argparse
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from test_bam_dma_descriptors_arm64 import DescriptorModule, CHAN, BDEV, DEV, FIFO, RESOURCE
from test_soc_fan_emulation import MEM, MASK, arm

HEAP, SG = MEM + 0x5000, MEM + 0xa000
MAX_CHUNK = 32760
LAYOUT = {
    "off_scatterlist_length": 0xc, "off_scatterlist_dma_address": 0x10,
    "off_scatterlist_dma_length": 0x18, "size_scatterlist": 0x20,
    "off_bam_async_desc_length": 0xd8, "off_dma_async_tx_descriptor_chan": 0x10,
    "off_dma_async_tx_descriptor_tx_submit": 0x18,
    "off_dma_async_tx_descriptor_desc_free": 0x20, "off_virt_dma_desc_tx_result": 0x90,
}


def check_layout(path):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        assert elf["e_machine"] == "EM_AARCH64"
        symbols = elf.get_section_by_name(".symtab")
        result = {}
        for name in LAYOUT:
            symbol, = symbols.get_symbol_by_name(name)
            data = elf.get_section(symbol["st_shndx"]).data()
            pos = symbol["st_value"]
            result[name] = int.from_bytes(data[pos:pos + 8], "little")
        assert result == LAYOUT, result
    return result


class PrepModule(DescriptorModule):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name == "dma_alloc_attrs":
            assert a == DEV and b == 32768
            self.events.append(("alloc_dma", b, d, self.x(4)))
            if not self.case["alloc_fail"]:
                self.u64(c, 0x12345003)
                result = FIFO
        elif name == "__memset_io":
            assert b == 0 and c == 256
            self.put(a, bytes(c))
            self.events.append(("memset_io", c))
        elif name == "__kmalloc_noprof":
            assert 0 < a <= 0x5000
            self.events.append(("alloc_desc", a, b))
            if not self.case["alloc_fail"]:
                self.put(HEAP, bytes(a))
                result = HEAP
        elif name == "sg_next":
            assert a in self.sg_next
            result = self.sg_next[a]
            self.events.append(("sg_next", a - SG, result - SG if result else None))
        elif name == "dma_async_tx_descriptor_init":
            assert a == HEAP and b == CHAN
            self.u64(a + 0x10, b)
            self.events.append(("tx_init",))
        else:
            return super().service(uc, pc, size, ctx)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def alloc(self, case):
        self.setup(case)
        if not case["existing"]:
            self.u64(CHAN + 0x158, 0)
            self.u64(CHAN + 0x160, 0)
        self.u32(BDEV + 0x1b0, case["active"])
        self.byte(BDEV + 0x214, case["remote"])
        result = self.invoke("bam_alloc_chan", CHAN) & 0xffffffff
        assert not self.locked
        return (result, self.read(CHAN + 0x158, 8), self.read(CHAN + 0x160, 8),
                self.read(BDEV + 0x1b0, 4), self.read(BDEV + 0x200, 8),
                self.read(RESOURCE, 8), bytes(self.uc.mem_read(FIFO, 32768)).hex(),
                bytes(self.uc.mem_read(MEM + 0x4100, 256)).hex(),
                sorted((a - 0x7000000, self.read(a, 4)) for a in self.touched), list(self.events))

    def prep(self, case):
        self.setup(dict(remote=False))
        self.case = case
        lengths = case["lengths"]
        self.sg_next = {}
        addresses = [SG + i * (0x80 if case["chained"] else 0x20) for i in range(len(lengths))]
        for i, (addr, length) in enumerate(zip(addresses, lengths)):
            self.u32(addr + 0xc, length)
            self.u32(addr + 0x18, length)
            self.u64(addr + 0x10, 0x12340000 + i * 0x100000)
            self.sg_next[addr] = addresses[i + 1] if i + 1 < len(addresses) else 0
        result = self.invoke("bam_prep_slave_sg", CHAN, SG, len(lengths), case["direction"], case["flags"])
        assert not self.locked
        if not result:
            assert case["direction"] not in (1, 2, 3) or case["alloc_fail"]
            return (None, self.walk(CHAN + 0xa8), list(self.events))
        assert result == HEAP
        count = self.read(HEAP + 0xa8, 4)
        assert count == sum((n + MAX_CHUNK - 1) // MAX_CHUNK for n in lengths)
        assert self.walk(CHAN + 0xa8) == [HEAP + 0x98]
        assert self.read(HEAP + 0x10, 8) == CHAN
        assert self.read(HEAP + 4, 4) == case["flags"]
        assert self.read(HEAP + 0xd0, 4) == case["direction"]
        assert self.read(HEAP + 0xb8, 8) == HEAP + 0xe0
        assert self.read(HEAP + 0xd8, 8) == sum(lengths)
        assert self.read(HEAP + 0xb0, 2) == ((0x1000 if case["flags"] & 32 else 0) |
                                              (0x4000 if case["flags"] & 1 else 0))
        raw = bytes(self.uc.mem_read(HEAP + 0xe0, count * 8))
        expected = []
        for i, length in enumerate(lengths):
            for offset in range(0, length, MAX_CHUNK):
                expected.append(struct.pack("<IHH", 0x12340000 + i * 0x100000 + offset,
                                            min(MAX_CHUNK, length - offset),
                                            0x800 if case["flags"] & 128 else 0))
        assert raw == b"".join(expected)
        callbacks = tuple(self.names.get(self.read(HEAP + off, 8), "unknown") for off in (0x18, 0x20))
        assert callbacks == ("vchan_tx_submit", "vchan_tx_desc_free"), callbacks
        return (count, self.read(HEAP + 0xb0, 2), raw.hex(), callbacks, list(self.events))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "layout"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    check_layout(args.layout)
    stock, candidate = (PrepModule(p) for p in (args.stock, args.candidate))
    coverage = Counter()
    for remote, existing, fail, active, powered in itertools.product(
            (False, True), (False, True), (False, True), (0, 1, 2), (False, True)):
        case = dict(remote=remote, existing=existing, alloc_fail=fail, active=active, powered=powered)
        left, right = stock.alloc(case), candidate.alloc(case)
        assert left == right, ("alloc", case, left[:6], right[:6], left[-1], right[-1])
        coverage["alloc_cases"] += 1
        if any(e[0] == "alloc_dma" for e in left[-1]):
            coverage["dma_alloc_attempts"] += 1
        if any(e[0] == "memset_io" for e in left[-1]):
            coverage["remote_clears"] += 1
    sizes = ((1,), (32759,), (32760,), (32761,), (65520,), (1, 32761, 65521))
    for lengths, direction, flags, fail, chained in itertools.product(
            sizes, range(5), (0, 1, 32, 128, 33, 129, 160, 161), (False, True), (False, True)):
        case = dict(lengths=lengths, direction=direction, flags=flags, alloc_fail=fail, chained=chained)
        left, right = stock.prep(case), candidate.prep(case)
        assert left == right, ("prep", case, left, right)
        coverage["prep_cases"] += 1
        if left[0] is not None:
            coverage["successful_preparations"] += 1
            if left[0] > len(lengths):
                coverage["split_transfers"] += 1
    assert all(coverage[k] for k in ("dma_alloc_attempts", "remote_clears", "split_transfers",
                                     "successful_preparations"))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          layout_constants=len(LAYOUT), coverage=dict(coverage), differences=0,
                          device_access=False, limitations=["Allocation, scatterlist traversal and kernel services are modeled.",
                          "No real DMA mapping, transfers, concurrency or hardware timing are tested."]), indent=2))


if __name__ == "__main__":
    main()
