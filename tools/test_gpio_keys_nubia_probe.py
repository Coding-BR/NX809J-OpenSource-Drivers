#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare Nubia GPIO key probe using synthetic device-tree and kernel services."""
import argparse
import hashlib
import json
from itertools import product
from pathlib import Path

from test_gpio_keys_nubia_emulation import KeysModule, MEM, MASK, arm, signed32


class ProbeModule(KeysModule):
    def setup_probe(self, case):
        self.case = case
        self.put(MEM + 0x1000, bytes(0xf000))
        self.events = []
        self.heap, self.alloc, self.irqs = MEM + 0x5000, 0, 0
        self.pdev, self.input = MEM + 0x1000, MEM + 0x3000
        self.dev, self.parent = self.pdev + 0x10, MEM + 0xc000
        self.fws = [MEM + 0xd018 + i * 0x100 for i in range(case["buttons"])]
        self.put(MEM + 0xf000, b"gpio-keys_nubia\0")
        self.u64(self.pdev, MEM + 0xf000)
        self.u64(self.dev + 0x2e8, self.parent)
        self.u64(self.dev + 0x2f0, MEM + 0xc018)
        self.u64(MEM + 0xc020, self.externals["of_fwnode_ops"])
        for i, fw in enumerate(self.fws):
            self.u64(fw + 8, self.externals["of_fwnode_ops"])
            self.put(MEM + 0xf100 + i * 0x10, f"button{i}\0".encode())

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        r = 0
        if name in ("_printk", "_dev_err", "_dev_warn", "__mutex_init", "init_timer_key"):
            pass
        elif name == "strcmp":
            left, right = self.string(a), self.string(b)
            r = (left > right) - (left < right)
        elif name == "device_get_child_node_count":
            r = len(self.fws)
        elif name in ("device_get_next_child_node", "of_get_next_child"):
            nodes = self.fws if name == "device_get_next_child_node" else [f - 0x18 for f in self.fws]
            if nodes and not b:
                r = nodes[0]
            elif b in nodes and nodes.index(b) + 1 < len(nodes):
                r = nodes[nodes.index(b) + 1]
        elif name == "device_property_present":
            r = int(self.string(b) == b"autorepeat" and self.case["repeat"])
        elif name == "device_property_read_string":
            r = -22
        elif name in ("fwnode_property_present", "fwnode_property_read_string",
                      "of_property_read_string", "fwnode_property_read_u32_array"):
            key = self.string(b).decode()
            fw = a + 0x18 if name == "of_property_read_string" else a
            idx = self.fws.index(fw) if fw in self.fws else -1
            if name == "fwnode_property_present":
                r = int(idx == 0 and key in ("wakeup-source", "linux,can-disable")
                        and self.case["wakeup"])
            elif name in ("fwnode_property_read_string", "of_property_read_string"):
                if key == "label" and idx >= 0 and self.case["labels"]:
                    self.u64(c, MEM + 0xf100 + idx * 0x10)
                else:
                    r = -22
            elif key == "linux,code" and self.case["failure"] == "code":
                r = -22
            elif idx >= 0 and key in ("linux,code", "linux,input-type",
                                       "wakeup-event-action", "debounce-interval"):
                values = {"linux,code": 115 if idx == 0 else 15,
                          "linux,input-type": 1 if idx == 0 else 5,
                          "wakeup-event-action": self.case["action"],
                          "debounce-interval": self.case["debounce"]}
                self.u32(c, values[key])
            else:
                r = -22
        elif name == "irq_of_parse_and_map":
            r = 50 if self.case["mode"] == "irq" else 0
        elif name == "devm_kmalloc":
            self.alloc += 1
            if self.case["failure"] == f"alloc{self.alloc}":
                r = 0
            else:
                r = self.heap
                self.heap += (b + 15) & ~15
                assert self.heap < MEM + 0xb000
                self.put(r, bytes(b))
        elif name == "devm_input_allocate_device":
            r = 0 if self.case["failure"] == "input" else self.input
        elif name == "devm_fwnode_gpiod_get_index":
            idx = self.fws.index(b)
            if self.case["failure"] == "gpio":
                r = -517
            elif self.case["mode"] == "irq":
                r = -2
            else:
                r = MEM + 0xe800 + idx * 8
        elif name == "gpiod_set_debounce":
            r = -95 if self.case["software_debounce"] else 0
        elif name == "gpiod_to_irq":
            r = 30 + (a - MEM - 0xe800) // 8 if a else -22
        elif name == "of_get_named_gpio":
            key = self.string(b).decode()
            idx = (a + 0x18 - MEM - 0xd018) // 0x100
            if key == "gpios":
                r = 12 + idx
            else:
                r = 13 if self.case["paired"] and idx == len(self.fws) - 1 else -2
        elif name == "gpio_to_desc":
            number = signed32(a)
            r = MEM + 0xe800 + (number - 12) * 8 if number >= 0 else 0
        elif name == "devm_request_any_context_irq":
            self.irqs += 1
            callback = next((key for key, val in self.symbols.items()
                             if val == c and key in ("gpio_keys_gpio_isr", "gpio_keys_irq_isr")), "?")
            self.events.append((name, signed32(b), callback, d))
            failure = self.case["failure"]
            r = -16 if failure == "irq" or (failure == "irq2" and self.irqs == 2) else 0
        elif name == "input_set_capability":
            self.events.append((name, b & 0xffffffff, c & 0xffff))
        elif name == "__devm_add_action":
            r = -12 if self.case["failure"] == "action" else 0
        elif name == "input_register_device":
            self.events.append((name,))
            r = -5 if self.case["failure"] == "register" else 0
        elif name in ("device_set_wakeup_capable", "device_wakeup_enable", "device_wakeup_disable"):
            self.events.append((name, b & 0xffffffff if name == "device_set_wakeup_capable" else 0))
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, r & MASK)

    def run(self, case):
        self.setup_probe(case)
        ret = signed32(self.invoke("gpio_keys_probe", self.pdev))
        state = []
        if not ret:
            data = self.read(self.dev + 0x98, 8)
            for i in range(case["buttons"]):
                bdata = data + 0x48 + i * 0x110
                state.append(tuple(signed32(self.read(bdata + off, 4))
                                   for off in (0xb8, 0xbc, 0xc0, 0xc4, 0xc8, 0x100))
                             + (bool(self.read(bdata + 0x10, 8)),
                                self.read(self.read(bdata + 0x18, 8), 2)))
            state.append((self.string(self.read(self.input, 8)),
                          self.string(self.read(self.input + 8, 8))))
        return ret, self.events[:], state


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = ProbeModule(args.stock), ProbeModule(args.candidate)
    cases, mismatches, examples = 0, 0, []
    for buttons, mode, paired, labels, wakeup, action, sw, failure in product(
            (1, 2), ("gpio", "irq"), (False, True), (False, True),
            (False, True), (0, 1, 2), (False, True),
            (None, "alloc1", "alloc2", "alloc3", "input", "gpio", "irq", "irq2",
             "register", "action", "code")):
        case = dict(buttons=buttons, mode=mode, paired=paired, labels=labels,
                    wakeup=wakeup, action=action, software_debounce=sw,
                    debounce=5, repeat=True, failure=failure)
        left, right = stock.run(case), candidate.run(case)
        cases += 1
        if left != right:
            mismatches += 1
            if len(examples) < 8:
                examples.append(dict(case=case, stock=repr(left), candidate=repr(right)))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          cases=cases, mismatch_count=mismatches, examples=examples,
                          limitations=["Device-tree, GPIO, IRQ and allocation services are mocked",
                                       "Platform-data boards and concurrent IRQ delivery are untested"]),
                     indent=2))
    if mismatches:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
