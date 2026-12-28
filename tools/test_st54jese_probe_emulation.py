#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare ST54J probe/remove with a mocked kernel and device tree."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_soc_fan_emulation import Module, MEM, MASK, arm


class ProbeModule(Module):
    # kmalloc_caches is kernel data, so give it a separate mapped address.
    external_data = {"kmalloc_caches": MEM + 0xe000}

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c = (self.x(i) for i in range(3))
        result = 0
        if name in ("_dev_info", "_dev_err", "_dev_warn", "_printk",
                    "__mutex_init", "mutex_lock", "mutex_unlock",
                    "_raw_spin_lock_irq", "_raw_spin_unlock_irq"):
            pass
        elif name == "__kmalloc_cache_noprof":
            self.events.append(("alloc", c))
            if not self.case["alloc_fail"]:
                result = MEM + 0x4000
                self.put(result, bytes(0x100))
        elif name == "kfree":
            if a:
                assert a == MEM + 0x4000, hex(a)
                self.events.append(("free", "data"))
        elif name == "device_create":
            self.events.append(("create", c & 0xffffffff))
            result = (-12 & MASK) if self.case["create_fail"] else MEM + 0x9000
        elif name == "device_destroy":
            self.events.append(("destroy", b & 0xffffffff))
        elif name in ("__list_add_valid_or_report", "__list_del_entry_valid_or_report"):
            result = 1
        elif name == "of_find_compatible_node":
            result = MEM + 0x6000 if self.case["node"] else 0
        elif name == "of_get_named_gpio":
            key = self.string(b)
            assert key in (b"gpio-chip_en-std", b"gpio-power_nreset-std"), key
            result = self.case["chip"] if key == b"gpio-chip_en-std" else self.case["power"]
        elif name == "of_get_property":
            assert self.string(b) == b"power_mode"
            mode = self.case["mode"]
            if mode is not None:
                self.put(MEM + 0x6800, mode.encode() + b"\0")
                result = MEM + 0x6800
        elif name == "strcmp":
            x, y = self.string(a), self.string(b)
            result = (x > y) - (x < y)
        elif name == "gpio_request":
            self.events.append((name, a & 0xffffffff, self.string(b).decode()))
            result = self.case["request_error"]
        elif name == "gpio_to_desc":
            result = MEM + 0x7000 + (a & 255) * 8
        elif name in ("gpiod_direction_input", "gpiod_direction_output_raw", "gpiod_set_raw_value"):
            pin = (a - MEM - 0x7000) // 8
            self.events.append((name, pin, b & 0xffffffff if name != "gpiod_direction_input" else None))
            if name != "gpiod_set_raw_value":
                result = self.case["direction_error"]
        elif name == "ktime_get":
            result = 100000000
        else:
            raise AssertionError(f"Unexpected probe service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def scenario_probe(self, case):
        self.case, self.events = case, []
        self.put(MEM, bytes(0x10000))
        self.u64(MEM + 0xe040, MEM + 0xe800)
        head, minors = self.symbols["device_list"], self.symbols["minors"]
        self.u64(head, head)
        self.u64(head + 8, head)
        self.u64(minors, case["minors"])
        spi, data = MEM + 0x5000, MEM + 0x4000
        self.u32(spi + 0x398, 2000000)
        self.byte(spi + 0x3ac, 8)
        ret = self.invoke("st54spi_probe", spi) & 0xffffffff
        state = None
        if not ret:
            assert self.read(spi + 0x98, 8) == data
            state = tuple(self.read(data + off, n) for off, n in
                          ((0, 4), (0x78, 4), (0x7c, 4), (0x80, 4), (0x84, 4), (0xb0, 8)))
            state += (self.read(spi + 0x3ac, 1), self.read(spi + 0x474, 2),
                      self.read(spi + 0x476, 1), self.read(minors, 8),
                      self.read(head, 8) == data + 0x18)
            if case["remove"]:
                if case["busy"]:
                    self.u32(data + 0x58, 1)
                self.invoke("st54spi_remove", spi)
                state += (self.read(data + 8, 8) == 0, self.read(data + 16, 8) == 0,
                          self.read(head, 8) == head, self.read(minors, 8))
        return ret, state, self.events


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    stock, candidate = ProbeModule(args.stock), ProbeModule(args.candidate)
    cases = 0
    for alloc_fail, create_fail, node, pins, mode, request_error, direction_error, remove, busy, minors in itertools.product(
            (False, True), (False, True), (False, True), ((17, 18), (-2, -2), (17, -517), (0, 0)),
            (None, "ST54J", "ST54L", "none", "other"), (0, -16), (0, -5),
            (False, True), (False, True), (0, 1, 2, 3)):
        case = dict(alloc_fail=alloc_fail, create_fail=create_fail, node=node,
                    chip=pins[0], power=pins[1], mode=mode, request_error=request_error,
                    direction_error=direction_error, remove=remove, busy=busy, minors=minors)
        left, right = stock.scenario_probe(case), candidate.scenario_probe(case)
        assert left == right, ("probe", case, left, right)
        expected = -12 if alloc_fail or (create_fail and not (minors & 1)) else -19 if minors & 1 else 0
        assert left[0] == (expected & 0xffffffff), (case, left)
        if not expected:
            assert left[1][6:9] == (8, 20, 0), (case, left)
        cases += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          cases=cases, differences=0,
                          limitations=["Device tree, GPIO, allocation and locks are mocked",
                                       "GPIO request and direction errors are only observed, not repaired",
                                       "Real concurrency and hardware are untested"]), indent=2))


if __name__ == "__main__":
    main()
