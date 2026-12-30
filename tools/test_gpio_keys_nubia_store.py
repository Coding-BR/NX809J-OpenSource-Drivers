#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare sysfs key/switch disable transitions with mocked kernel services."""
import argparse
import hashlib
import json
from itertools import product
from pathlib import Path

from test_gpio_keys_nubia_emulation import KeysModule, MEM, MASK, arm, signed32


class StoreModule(KeysModule):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c = (self.x(i) for i in range(3))
        result = 0
        if name == "bitmap_zalloc":
            self.events.append((name, a & 0xffffffff))
            if self.mode != "alloc_fail":
                result = MEM + 0x9000
                self.put(result, bytes(0x100))
        elif name == "bitmap_parselist":
            self.events.append((name, c & 0xffffffff))
            if self.mode == "parse_fail":
                result = -22
            else:
                for code in self.requested:
                    old = self.read(b + (code // 64) * 8, 8)
                    self.u64(b + (code // 64) * 8, old | (1 << (code % 64)))
        elif name in ("bitmap_free", "mutex_lock", "mutex_unlock"):
            self.events.append((name,))
        elif name in ("disable_irq", "enable_irq"):
            self.events.append((name, a & 0xffffffff))
        elif name in ("cancel_delayed_work_sync", "timer_delete_sync"):
            self.events.append((name, a - MEM))
        elif name == "_printk":
            fmt = self.string(a)
            self.events.append((name, fmt.decode(), signed32(b), signed32(c)))
        elif name == "scnprintf":
            assert self.string(c) == b"%*pbl"
            nbits, bitmap = self.x(3), self.x(4)
            bits = [i for i in range(nbits) if self.read(bitmap + i // 8, 1) & (1 << (i % 8))]
            ranges = []
            for bit in bits:
                if ranges and bit == ranges[-1][-1] + 1:
                    ranges[-1][-1] = bit
                else:
                    ranges.append([bit, bit])
            data = ",".join(str(lo) if lo == hi else f"{lo}-{hi}" for lo, hi in ranges).encode()
            data = data[:max(0, b - 1)]
            self.put(a, data + b"\0")
            result = len(data)
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def run(self, case):
        typ, can, initial, gpio, secondary, requested, mode = case
        self.mode = mode
        codes = (15, 1, 16) if typ == 1 else (3, 1, 5)
        self.requested = [codes[i] for i in range(3) if requested & (1 << i)]
        if mode == "unsupported":
            self.requested.append(7)
        self.events = []
        self.put(MEM + 0x1000, bytes(0xa000))
        self.u64(MEM + 0x2000, MEM + 0x3000)
        self.u64(MEM + 0x2008, MEM + 0x5000)
        self.u32(MEM + 0x3008, 3)
        bit_offset = 0xc8 if typ == 1 else 0x30
        self.u64(MEM + 0x5000 + bit_offset, (1 << codes[0]) | (1 << codes[2]))
        for i in range(3):
            bd = MEM + 0x2048 + i * 0x110
            button = MEM + 0x4000 + i * 0x40
            code = MEM + 0x4800 + i * 8
            self.u64(bd, button)
            self.u64(bd + 8, MEM + 0x5000)
            self.u64(bd + 0x10, MEM + 0x7000 + i * 0x100 if gpio & (1 << i) else 0)
            self.u64(bd + 0x18, code)
            self.put(code, codes[i].to_bytes(2, "little"))
            self.u32(button + 0x18, typ if i != 1 else (5 if typ == 1 else 1))
            self.byte(button + 0x28, (can >> i) & 1)
            self.u32(bd + 0xbc, 40 + i)
            self.u32(bd + 0xc0, 50 + i if secondary & (1 << i) else 0)
            self.byte(bd + 0x108, (initial >> i) & 1)
        ret = signed32(self.invoke("gpio_keys_attr_store_helper", MEM + 0x2000,
                                   MEM + 0x6000, typ))
        flags = tuple(self.read(MEM + 0x2048 + i * 0x110 + 0x108, 1) for i in range(3))
        return ret, flags, self.events[:]

    def show(self, typ, disabled, gpio_mask, only_disabled, allocation_failure, codes):
        self.mode = "alloc_fail" if allocation_failure else "valid"
        self.events = []
        self.put(MEM + 0x1000, bytes(0xa000))
        self.u64(MEM + 0x2000, MEM + 0x3000)
        self.u64(MEM + 0x2008, MEM + 0x5000)
        self.u32(MEM + 0x3008, 3)
        for i in range(3):
            bd = MEM + 0x2048 + i * 0x110
            button = MEM + 0x4000 + i * 0x40
            code = MEM + 0x4800 + i * 8
            self.u64(bd, button)
            self.u64(bd + 0x10, MEM + 0x7000 + i * 0x100 if gpio_mask & (1 << i) else 0)
            self.u64(bd + 0x18, code)
            self.put(code, codes[i].to_bytes(2, "little"))
            self.u32(button + 0x18, typ if i != 1 else (5 if typ == 1 else 1))
            self.byte(bd + 0x108, (disabled >> i) & 1)
        ret = signed32(self.invoke("gpio_keys_attr_show_helper", MEM + 0x2000,
                                   MEM + 0x6000, typ, int(only_disabled)))
        return ret, self.string(MEM + 0x6000).decode(), self.events[:]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = StoreModule(args.stock), StoreModule(args.candidate)
    count = mismatches = 0
    examples = []
    transitions = 0
    for case in product((1, 5), range(8), range(8), (0, 7), (0, 7), range(8),
                        ("valid", "alloc_fail", "parse_fail", "unsupported")):
        left, right = stock.run(case), candidate.run(case)
        count += 1
        transitions += int(any(e[0] in ("disable_irq", "enable_irq") for e in left[2]))
        if left != right:
            mismatches += 1
            if len(examples) < 8:
                examples.append(dict(case=case, stock=left, candidate=right))
    show_cases = 0
    for typ in (1, 5):
        codesets = ((15, 1, 18), (0, 1, 2), (0, 2, 767)) if typ == 1 else (
            (3, 1, 5), (0, 1, 2), (0, 2, 15))
        for rest in product(range(8), (0, 7), (False, True), (False, True), codesets):
            case = (typ, *rest)
            left, right = stock.show(*case), candidate.show(*case)
            show_cases += 1
            if left != right:
                mismatches += 1
                if len(examples) < 8:
                    examples.append(dict(show_case=case, stock=left, candidate=right))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          cases=count, show_cases=show_cases, cases_with_irq_transitions=transitions,
                          mismatch_count=mismatches, examples=examples,
                          limitations=["Bitmap parsing and kernel services are mocked",
                                       "Concurrent sysfs writes and real IRQs are untested"]),
                     indent=2))
    if mismatches or not transitions:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
