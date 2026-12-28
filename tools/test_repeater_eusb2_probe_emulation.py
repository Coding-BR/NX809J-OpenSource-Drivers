#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare eUSB2 repeater probe decisions with mocked kernel resources."""
import argparse
import hashlib
import json
from itertools import product
from pathlib import Path

from test_soc_fan_emulation import Module, MEM, MASK, arm


class ProbeModule(Module):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name in ("_dev_err", "_dev_info", "_printk", "__mutex_init"):
            pass
        elif name == "devm_kmalloc":
            self.alloc_index += 1
            if self.alloc_index != self.fail_alloc:
                result = self.next_alloc
                self.next_alloc += (b + 31) & ~15
                self.put(result, bytes(b))
        elif name == "dev_get_regmap":
            result = 0 if self.failure == "regmap" else MEM + 0x9000
        elif name == "devm_regulator_get":
            supply = self.string(b).decode()
            self.events.append((name, supply))
            result = MASK - 18 if self.failure == supply else MEM + (0x9100 if supply == "vdd3" else 0x9200)
        elif name == "of_property_count_elems_of_size":
            prop = self.string(b).decode()
            self.events.append((name, prop))
            result = self.counts[prop]
        elif name == "of_property_read_variable_u32_array":
            prop = self.string(b).decode()
            self.events.append((name, prop))
            if prop == "reg":
                self.u32(c, 0x100)
            else:
                for i in range(d & 0xffffffff):
                    self.u32(c + 4 * i, i + 1)
            result = -22 if self.failure == prop else 0
        elif name == "usb_add_repeater_dev":
            self.events.append((name,))
            result = -5 if self.failure == "usb_add" else 0
        elif name == "debugfs_create_dir":
            result = MEM + 0x9300
        elif name == "debugfs_create_x8":
            self.events.append((name, self.string(a).decode(), b & 0xffffffff))
        elif name == "class_create":
            self.events.append((name, self.string(a).decode()))
            result = MASK - 4 if self.failure == "class" else MEM + 0x9400
        elif name == "device_create":
            self.events.append((name, self.string(self.x(4)).decode()))
            result = MASK - 4 if self.failure == "device" else MEM + 0x9500
        elif name == "sysfs_create_group":
            self.events.append((name,))
            result = -5 if self.failure == "sysfs" else 0
        elif name == "device_destroy":
            self.events.append((name,))
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def scenario(self, case):
        normal, host, self.failure, self.fail_alloc = case
        self.counts = {"qcom,param-override-seq": normal, "qcom,host-param-override-seq": host}
        self.events, self.alloc_index, self.next_alloc = [], 0, MEM + 0x2000
        pdev = MEM + 0x1000
        self.put(pdev, bytes(0x500))
        self.u64(pdev + 0x70, MEM + 0x9600)
        self.u64(pdev + 0x2f8, MEM + 0x9700)
        self.put(MEM + 0x9800, b"test-device\0")
        self.u64(pdev + 0x10 + 0x70, MEM + 0x9800)
        self.u64(self.symbols["repeater_tune_class"], 0)
        ret = self.invoke("eusb2_repeater_probe", pdev) & 0xffffffff
        er = self.read(pdev + 0xa8, 8)
        if not er:
            return ret, self.events, None
        tune = self.read(er + 0xb0, 8)
        return (ret, self.events, self.read(er + 0x60, 2), self.read(er + 0x88, 8),
                self.read(er + 0x90, 4), self.read(er + 0xa8, 2), bool(tune))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = ProbeModule(args.stock), ProbeModule(args.candidate)
    cases, mismatches, differences = 0, 0, []
    for case in product((-2, 0, 1, 2, 4), (-2, 0, 1, 2),
                        ("", "regmap", "reg", "vdd3", "vdd18",
                         "qcom,param-override-seq", "qcom,host-param-override-seq",
                         "usb_add", "class", "device", "sysfs"),
                        (-1, 1, 2, 3, 4, 5, 6, 7)):
        left, right = stock.scenario(case), candidate.scenario(case)
        cases += 1
        if left != right:
            mismatches += 1
            if len(differences) < 4:
                differences.append({"case": case, "stock": left, "candidate": right})
    print(json.dumps({"stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                      "cases": cases, "mismatch_count": mismatches, "differences": differences,
                      "limitations": ["Allocation, device tree, registration and debugfs are mocked",
                                      "No physical device or kernel resource lifetime tested"]}, indent=2))
    if mismatches:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
