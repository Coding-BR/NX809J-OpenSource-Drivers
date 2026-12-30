#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare soc_fan probe paths using a synthetic device tree and mocked services."""
from unicorn import UC_HOOK_CODE
import argparse
import hashlib
import json
from itertools import product
from pathlib import Path

from test_soc_fan_emulation import Module, MEM, MASK, STUB, arm


class ProbeModule(Module):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        if getattr(self, "control_mode", False) or (
                getattr(self, "active_remove", False) and name in (
                    "regulator_is_enabled", "regulator_disable", "regulator_enable",
                    "msleep", "gpiod_direction_output_raw")):
            return super().service(uc, pc, size, ctx)
        if name == "pwm_apply" and not self.control_mode and not self.active_remove:
            uc.reg_write(arm.UC_ARM64_REG_X0, 0)
            return
        if name in ("_printk", "pwm_apply"):
            return super().service(uc, pc, size, ctx)
        if name in ("mutex_lock", "mutex_unlock"):
            return  # Candidate serializes binding of the global chip pointer.
        a, b, c, d = (self.x(i) for i in range(4))
        fail = self.case["fail"]
        result = 0
        if name == "devm_kmalloc":
            self.events.append((name, b, c & 0xffffffff))
            result = 0 if fail == ("chip_alloc" if b == 0x58 else "fan_alloc") else (
                MEM + 0x2000 if b == 0x58 else MEM + 0x3000)
        elif name == "regulator_get":
            self.events.append((name, self.string(b).decode()))
            result = -517 if fail == "reg_get" else MEM + 0x7000
        elif name == "of_property_read_variable_u32_array":
            self.events.append((name, self.string(b).decode(), d, self.x(4)))
            if fail == "voltage":
                result = -22
            else:
                self.u32(c, 3000000)
                result = 1
        elif name == "regulator_set_voltage":
            self.events.append((name, b & 0xffffffff, c & 0xffffffff))
            result = -22 if fail == "set_voltage" else 0
        elif name == "regulator_is_enabled":
            self.events.append((name,))
            result = -5 if fail == "reg_error" else int(fail == "already_enabled")
        elif name == "devm_pinctrl_get":
            self.events.append((name,))
            result = -517 if fail == "pinctrl" else MEM + 0x7100
        elif name == "pinctrl_lookup_state":
            self.events.append((name, self.string(b).decode()))
            result = -22 if fail == "lookup" else MEM + 0x7200
        elif name == "pinctrl_select_state":
            self.events.append((name,))
            result = -22 if fail == "select" else 0
        elif name == "of_get_next_available_child":
            index = 0 if not b else 1 if b == MEM + 0xa100 else 2
            self.events.append((name, index))
            result = MEM + 0xa100 + index * 0x100 if index < self.case["children"] else 0
        elif name == "of_get_property":
            self.events.append((name, self.string(b).decode()))
            result = MEM + 0xb000 if self.case["label"] else 0
        elif name == "devm_fwnode_pwm_get":
            self.events.append((name, b == MEM + 0xa118, bool(c)))
            result = -517 if fail == "pwm_get" else MEM + 0x4000
        elif name == "of_get_named_gpio":
            key = self.string(b).decode()
            self.events.append((name, key, c & 0xffffffff))
            result = (-22 if fail == ("speed_gpio" if key == "fan,speed-gpio" else "pwm_gpio")
                      else 17 if key == "fan,speed-gpio" else 18)
        elif name == "gpio_request":
            self.events.append((name, a & 0xffffffff, self.string(b).decode()))
            result = -16 if fail == "gpio_request" else 0
        elif name == "gpio_to_desc":
            self.events.append((name, a & 0xffffffff))
            result = MEM + 0x8000 + (a & 0xff) * 8
        elif name == "gpiod_to_irq":
            self.events.append((name,))
            result = -22 if fail == "to_irq" else 42
        elif name == "request_threaded_irq":
            self.events.append((name, a & 0xffffffff, b == self.symbols["fan_speed_irq_proc"],
                                bool(c), d, self.string(self.x(4)).decode(),
                                self.x(5) == MEM + 0x2000))
            result = -16 if fail == "irq" else 0
        elif name == "disable_irq":
            self.events.append((name, a & 0xffffffff))
        elif name == "gpiod_get_raw_value":
            self.events.append((name,))
            result = 1
        elif name == "__mutex_init":
            self.events.append((name,))
        elif name == "hrtimer_init":
            self.events.append((name, b, c & 0xffffffff))
        elif name == "kobject_create_and_add":
            self.events.append((name, self.string(a).decode(), b == MEM + 0xc000))
            result = 0 if fail == "kobject" else MEM + 0xc100
        elif name in ("sysfs_create_group", "sysfs_remove_group"):
            attrs = self.read(b + 24, 8)
            items = []
            for i in range(8):
                attr = self.read(attrs + i * 8, 8)
                if not attr:
                    break
                items.append((self.string(self.read(attr, 8)).decode(), self.read(attr + 8, 2),
                              bool(self.read(attr + 16, 8)), bool(self.read(attr + 24, 8))))
            else:
                raise AssertionError("Unterminated attributes")
            self.events.append((name, self.string(self.read(b, 8)).decode(), items))
            result = -12 if name == "sysfs_create_group" and fail == "sysfs" else 0
        elif name in ("regulator_put", "gpio_free", "free_irq", "hrtimer_cancel", "kobject_put"):
            assert self.is_candidate
            resource = {"regulator_put": "supply", "gpio_free": "gpio", "free_irq": "irq",
                        "hrtimer_cancel": "timer", "kobject_put": "kobject"}[name]
            if resource == "timer":
                assert "sysfs" not in self.resources
            if resource == "supply" and getattr(self, "active_remove", False):
                assert not self.power
            if resource == "irq":
                assert a == 42 and b == MEM + 0x2000 and "timer" not in self.resources
            if resource == "gpio":
                assert a == 17 and "irq" not in self.resources
            if resource == "kobject":
                assert a == MEM + 0xc100 and "sysfs" not in self.resources
            if resource == "supply":
                assert a == MEM + 0x7000 and self.resources == {"supply"}
            self.resources.remove(resource)
            self.cleanup.append(name)
        else:
            raise AssertionError(f"Unexpected probe service {name}")
        if self.is_candidate:
            acquired = None
            if name == "regulator_get" and result > 0:
                acquired = "supply"
            elif name == "gpio_request" and result == 0:
                acquired = "gpio"
            elif name == "request_threaded_irq" and result == 0:
                acquired = "irq"
            elif name == "hrtimer_init":
                acquired = "timer"
            elif name == "kobject_create_and_add" and result:
                acquired = "kobject"
            elif name == "sysfs_create_group" and result == 0:
                acquired = "sysfs"
            elif name == "sysfs_remove_group":
                self.resources.remove("sysfs")
                self.cleanup.append(name)
            if acquired:
                assert acquired not in self.resources
                self.resources.add(acquired)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def probe(self, case, activate=False):
        self.case, self.events = case, []
        self.control_mode = self.active_remove = False
        case.setdefault("apply", 0)
        self.resources, self.cleanup = set(), []
        self.power, self.gpio = False, 0
        for addr, size in ((0x2000, 0x100), (0x3000, 0x100), (0x9000, 0x1000),
                           (0xa000, 0x1000), (0xb000, 0x100)):
            self.put(MEM + addr, bytes(size))
        self.put(MEM + 0x4000, bytes(0x100))
        self.put(MEM + 0x5000, bytes(0x400))
        self.put(MEM + 0x5800, bytes(0x100))
        self.u64(self.symbols["chip"], 0)
        self.u64(MEM + 0x9010 + 0x2e8, MEM + 0xa000)
        for addr in (0xa100, 0xa200):
            self.u64(MEM + addr, MEM + 0xb000)
        label = b"fan0\0" if case["fan_label"] else b"other\0"
        self.put(MEM + 0xb000, label)
        self.u64(self.externals["kernel_kobj"], MEM + 0xc000)
        self.u64(MEM + 0x4018, MEM + 0x5000)
        self.u64(MEM + 0x4020, 40000)
        self.u32(MEM + 0x4028, 1)
        self.byte(MEM + 0x4045, 0)
        self.u64(MEM + 0x5390, MEM + 0x5800)
        self.u64(MEM + 0x5818, STUB + 0x8000)
        result = self.invoke("nb_fan_probe", MEM + 0x9000) & 0xffffffff
        self.events.append(("driver_data", self.read(MEM + 0x90a8, 8) == MEM + 0x2000))
        if result == 0:
            if activate:
                assert self.is_candidate
                before = self.events.copy()
                assert self.invoke("nb_fan_probe", MEM + 0x9000) & 0xffffffff == (-16 & 0xffffffff)
                assert self.events == before
                self.control_mode = True
                self.put(MEM + 0x1000, b"1\0")
                self.invoke("fan_enable_store", 0, 0, MEM + 0x1000, 1)
                self.put(MEM + 0x1000, b"3\0")
                self.invoke("fan_level_store", 0, 0, MEM + 0x1000, 1)
                self.control_mode = False
                assert self.power and self.read(MEM + 0x2050, 1) == 1
                self.active_remove = True
            self.invoke("nb_fan_remove", MEM + 0x9000)
            if activate:
                assert not self.power and self.read(MEM + 0x2050, 1) == 0
            self.events.append(("driver_data_after_remove", self.read(MEM + 0x90a8, 8)))
        if self.is_candidate:
            assert not self.resources, (case, result, self.resources, self.cleanup)
            assert self.read(self.symbols["chip"], 8) == 0
            if result:
                assert self.read(MEM + 0x90a8, 8) == 0
        return result, self.events


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = ProbeModule(args.stock), ProbeModule(args.candidate)
    stock.is_candidate, candidate.is_candidate = False, True
    for module in (stock, candidate):
        module.names[STUB + 0x8000] = "pwm_apply"
        module.uc.hook_add(UC_HOOK_CODE, module.service, begin=STUB + 0x8000, end=STUB + 0x8000)
        module.u32(STUB + 0x7ffc, 0xddd097d0)
        module.u32(STUB + 0x8000, 0xd65f03c0)
    failures = (None, "chip_alloc", "reg_get", "voltage", "set_voltage", "already_enabled",
                "pinctrl", "lookup", "select", "fan_alloc", "pwm_get", "speed_gpio",
                "gpio_request", "to_irq", "irq", "pwm_gpio", "kobject", "sysfs", "reg_error")
    cases, differences, intentional = 0, [], {"already_enabled": 0, "invalid_label": 0,
                                                "invalid_irq": 0, "failure_publication": 0}
    for fail, children, label, fan_label in product(failures, range(3), range(2), range(2)):
        case = dict(fail=fail, children=children, label=label, fan_label=fan_label)
        right = candidate.probe(case)
        cases += 1
        if fail == "to_irq" and any(e[0] == "gpiod_to_irq" for e in right[1]):
            assert right[0] == (-22 & 0xffffffff)
            intentional["invalid_irq"] += 1
            continue
        left = stock.probe(case)
        if fail == "already_enabled" and any(e[0] == "regulator_is_enabled" for e in left[1]):
            assert left[0] == 1
            intentional["already_enabled"] += 1
            continue
        if children == 1 and not fan_label and any(e[0] == "of_get_property" for e in right[1]):
            assert right[0] == (-19 & 0xffffffff)
            intentional["invalid_label"] += 1
            continue
        # The candidate publishes driver data only after successful sysfs setup.
        if fail in ("kobject", "sysfs"):
            if right[0]:
                intentional["failure_publication"] += 1
            left = (left[0], [e for e in left[1] if e[0] != "driver_data"])
            right = (right[0], [e for e in right[1] if e[0] != "driver_data"])
        # Stock may make an extra read-only device-tree iterator call.
        left = (left[0], [e for e in left[1] if e[0] != "of_get_next_available_child"])
        right = (right[0], [e for e in right[1] if e[0] != "of_get_next_available_child"])
        if left != right and len(differences) < 5:
            differences.append({"case": case, "stock": left, "candidate": right})
    active_case = dict(fail=None, children=1, label=True, fan_label=True, apply=0, rpm=0)
    result, _ = candidate.probe(active_case, activate=True)
    assert result == 0
    print(json.dumps({"stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                      "cases": cases, "active_removal_cases": 1, "intentional_differences": intentional,
                      "differences": differences,
                      "limitations": ["Device tree, allocation, PWM, IRQ and regulator are mocked",
                                      "Candidate resource ownership and cleanup are checked with mocks",
                                      "Already-enabled supply, invalid labels and IRQ errors have intentional differences",
                                      "Real device binding and hardware are unverified"]}, indent=2))
    if differences:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
