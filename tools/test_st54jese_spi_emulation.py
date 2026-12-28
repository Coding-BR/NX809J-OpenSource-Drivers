#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare ST54J SPI message construction with mocked kernel services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_soc_fan_emulation import Module, MEM, MASK, arm


class SpiModule(Module):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c = (self.x(i) for i in range(3))
        result = 0
        if name == "memset":
            self.put(a, bytes([b & 255]) * c)
            result = a
        elif name == "memcpy":
            if c:
                self.put(a, bytes(uc.mem_read(b, c)))
            result = a
        elif name in ("_raw_spin_lock_irq", "_raw_spin_unlock_irq", "__check_object_size"):
            pass
        elif name == "__list_add_valid_or_report":
            result = 1
        elif name == "__kmalloc_noprof":
            assert not self.allocated
            if not self.case["alloc_fail"]:
                self.allocated = True
                result = MEM + 0x7000
                self.put(result, bytes(0x1000))
        elif name == "kfree":
            assert self.allocated and a == MEM + 0x7000
            self.allocated = False
        elif name in ("__arch_copy_from_user", "__arch_copy_to_user"):
            fail = self.case["copy_from_fail" if name.endswith("from_user") else "copy_to_fail"]
            if fail:
                result = c
            elif c:
                self.put(a, bytes(uc.mem_read(b, c)))
        elif name == "spi_sync":
            assert a == MEM + 0x5000
            head = b
            node = self.read(head, 8)
            transfers, total = [], 0
            while node != head:
                assert len(transfers) < 8
                t = node - 0x70
                tx, rx, length = self.read(t, 8), self.read(t + 8, 8), self.read(t + 0x10, 4)
                flags = self.read(t + 0x48, 2)
                bits, delay, speed = self.read(t + 0x4a, 1), self.read(t + 0x4c, 2), self.read(t + 0x58, 4)
                tx_data = bytes(uc.mem_read(tx, length)).hex() if tx and length else ""
                transfers.append((length, bool(tx), bool(rx), flags, bits, delay, speed, tx_data))
                if rx and length:
                    self.put(rx, bytes((i + len(transfers)) & 255 for i in range(length)))
                total += length
                node = self.read(node, 8)
            self.events.append(("spi_sync", transfers))
            result = self.case["status"]
            if not result:
                self.u32(head + 0x34, total)
        elif name == "__stack_chk_fail":
            raise AssertionError("Stack canary failed")
        else:
            raise AssertionError(f"Unexpected SPI service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def run_ioc(self, cmd, alloc_fail, copy_fail):
        self.case = dict(alloc_fail=alloc_fail, copy_from_fail=copy_fail)
        self.events, self.allocated = [], False
        self.put(MEM, bytes(0x10000))
        self.u32(MEM + 0x1000, 0xdeadbeef)
        payload = bytes(range(96))
        self.put(MEM + 0x6000, payload)
        result = self.invoke("st54spi_get_ioc_message", cmd, MEM + 0x6000, MEM + 0x1000)
        count = self.read(MEM + 0x1000, 4)
        if result == MEM + 0x7000:
            assert self.allocated
            data = bytes(self.uc.mem_read(result, count * 32))
            self.allocated = False  # The caller owns this allocation.
            result = "allocated"
        else:
            assert not self.allocated
            data = b""
        return result, count, data

    def run_message(self, case):
        self.case, self.events, self.allocated = case, [], False
        self.put(MEM, bytes(0x10000))
        self.u32(self.symbols["bufsiz"], 32)
        data = MEM + 0x4000
        self.u64(data + 8, 0 if case["disconnected"] else MEM + 0x5000)
        self.u64(data + 0x60, MEM + 0x2000)
        self.u64(data + 0x68, MEM + 0x3000)
        self.u32(data + 0x78, 1000000)
        for i, (length, direction) in enumerate(case["xfers"]):
            tx, rx = MEM + 0x6000 + i * 0x100, MEM + 0xa000 + i * 0x100
            self.put(tx, bytes((i * 17 + j) & 255 for j in range(length)))
            # Linux spi_ioc_transfer is 32 bytes on both supported ABIs.
            packed = struct.pack("<QQIIHBBBBBB", tx if direction & 1 else 0,
                                 rx if direction & 2 else 0, length, 0 if i == 0 else 2000000,
                                 i + 3, 8 + i, i & 1, 1, 1, 0, 0)
            self.put(MEM + 0x1000 + 32 * i, packed)
        result = self.invoke("st54spi_message", data, MEM + 0x1000, len(case["xfers"])) & 0xffffffff
        assert not self.allocated
        rx = [bytes(self.uc.mem_read(MEM + 0xa000 + i * 0x100, length)).hex()
              for i, (length, _) in enumerate(case["xfers"])]
        return result, self.events, rx


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    stock, candidate = SpiModule(args.stock), SpiModule(args.candidate)
    cases = 0
    for length, direction, count, status, fault in itertools.product(
            (0, 1, 16, 32, 33), range(4), (1, 2, 3), (0, -5),
            ("none", "alloc", "from", "to", "disconnected")):
        xfers = [(length, direction)] * count
        case = dict(xfers=xfers, status=status, alloc_fail=fault == "alloc",
                    copy_from_fail=fault == "from", copy_to_fail=fault == "to",
                    disconnected=fault == "disconnected")
        left, right = stock.run_message(case), candidate.run_message(case)
        assert left == right, (case, left, right)
        cases += 1
    # Check that the mock reaches each intended success and failure path.
    for fault, expected in (("none", 16), ("alloc", -12), ("from", -14),
                            ("to", -14), ("disconnected", -108), ("sync", -5)):
        case = dict(xfers=[(16, 3)], status=-5 if fault == "sync" else 0,
                    alloc_fail=fault == "alloc", copy_from_fail=fault == "from",
                    copy_to_fail=fault == "to", disconnected=fault == "disconnected")
        for module in (stock, candidate):
            result, _, _ = module.run_message(case)
            assert result == (expected & 0xffffffff), ("message_expected", fault, result)
    mixed_cases = 0
    for xfers, status, fault in itertools.product(
            ([(17, 1), (16, 2)], [(17, 3), (16, 3)], [(31, 3), (1, 3)],
             [(32, 1), (32, 2)], [(0, 3), (8, 0), (24, 3)]),
            (0, -5), ("none", "alloc", "from", "to", "disconnected")):
        case = dict(xfers=xfers, status=status, alloc_fail=fault == "alloc",
                    copy_from_fail=fault == "from", copy_to_fail=fault == "to",
                    disconnected=fault == "disconnected")
        left, right = stock.run_message(case), candidate.run_message(case)
        assert left == right, ("mixed", case, left, right)
        mixed_cases += 1
    ioc_cases = 0
    for magic, nr, direction, length, alloc_fail, copy_fail in itertools.product(
            (ord("k"), ord("x")), (0, 1), (1, 2, 3), (0, 1, 31, 32, 64, 96),
            (False, True), (False, True)):
        cmd = (direction << 30) | (length << 16) | (magic << 8) | nr
        left, right = stock.run_ioc(cmd, alloc_fail, copy_fail), candidate.run_ioc(cmd, alloc_fail, copy_fail)
        assert left == right, ("ioc", hex(cmd), alloc_fail, copy_fail, left, right)
        if magic != ord("k") or nr or direction != 1:
            expected, expected_count = (-25 & MASK), 0xdeadbeef
        elif length % 32:
            expected, expected_count = (-22 & MASK), 0xdeadbeef
        else:
            expected_count = length // 32
            expected = (0 if not length else (-12 & MASK) if alloc_fail else
                        (-14 & MASK) if copy_fail else "allocated")
        assert left[:2] == (expected, expected_count), ("ioc_expected", hex(cmd), left)
        ioc_cases += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          message_cases=cases, mixed_message_cases=mixed_cases, ioctl_message_cases=ioc_cases,
                          cases=cases + mixed_cases + ioc_cases, differences=0,
                          limitations=["SPI, allocation and user copies are mocked",
                                       "No real secure element or hardware was accessed"]), indent=2))


if __name__ == "__main__":
    main()
