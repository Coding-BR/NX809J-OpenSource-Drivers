#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the eUSB2 repeater's register-tuning sysfs interface with mocked services."""
import argparse
import hashlib
import json
from itertools import product
from pathlib import Path

from test_repeater_eusb2_emulation import RepeaterModule
from test_soc_fan_emulation import MEM, MASK, arm


class TuneModule(RepeaterModule):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name == "kstrndup":
            result = MEM + 0x6800
            data = self.string(a)[:b]
            self.put(result, data + b"\0")
        elif name == "kfree":
            pass
        elif name == "strnlen":
            result = min(len(self.string(a)), b)
        elif name == "sized_strscpy":
            data = self.string(b)
            self.put(a, data[:max(0, c - 1)] + b"\0")
            result = len(data) if len(data) < c else -7
        elif name == "strim":
            data = self.string(a)
            stripped = data.rstrip()
            self.byte(a + len(stripped), 0)
            result = a + len(stripped) - len(stripped.lstrip())
        elif name == "strsep":
            ptr = self.read(a, 8)
            if ptr:
                data = self.string(ptr)
                delim = self.string(b)
                cut = next((i for i, v in enumerate(data) if v in delim), -1)
                result = ptr
                if cut < 0:
                    self.u64(a, 0)
                else:
                    self.byte(ptr + cut, 0)
                    self.u64(a, ptr + cut + 1)
        elif name == "kstrtou8":
            try:
                raw = self.string(a).decode().strip()
                if raw.startswith("-") or not raw:
                    raise ValueError()
                value = int(raw, b & 0xffffffff)
                if not 0 <= value <= 255:
                    result = -34
                else:
                    self.byte(c, value)
            except ValueError:
                result = -22
        elif name == "strcmp":
            x, y = self.string(a), self.string(b)
            result = (x > y) - (x < y)
        elif name == "scnprintf":
            fmt = self.string(c).decode()
            values = (d, self.x(4))
            if fmt == "%s":
                output = self.string(d)
            else:
                output = (fmt % values).encode()
            output = output[:max(0, b - 1)]
            self.put(a, output + b"\0")
            result = len(output)
        else:
            return super().service(uc, pc, size, ctx)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def scenario(self, case):
        operation, text, default, count, self.fail_at = case
        self.events, self.registers = [], {}
        self.regmap_index = self.regulator_index = self.status_reads = 0
        self.ready_after, self.load_result = 1, 0
        er, tune, ops, dev = (MEM + x for x in (0x2000, 0x4000, 0x5000, 0x7000))
        self.put(er, bytes(0xb8))
        self.put(tune, bytes(0x70))
        self.put(dev, bytes(0x200))
        self.u64(dev + 0x98, tune)
        self.u64(er, dev)
        self.u64(er + 0x58, MEM + 0x7100)
        self.put(er + 0x60, (0x100).to_bytes(2, "little"))
        self.u64(tune, er)
        self.u64(tune + 8, ops)
        self.u64(tune + 0x10, dev)
        self.u64(ops, self.symbols["eusb2_repeater_reg_read"])
        self.u64(ops + 8, self.symbols["eusb2_repeater_reg_write"])
        self.byte(tune + 0x50, default)
        self.u64(tune + 0x58, MEM + 0x6300)
        self.put(MEM + 0x6300, bytes(100))
        self.u64(tune + 0x60, MEM + 0x6400)
        self.put(MEM + 0x6400, bytes((0x51, 2, 0x52, 3)) + bytes(8))
        self.u32(tune + 0x68, count)
        self.put(MEM + 0x6800, text.encode() + b"\0")
        if operation == "store":
            ret = self.invoke("diagram_param_store", dev, 0, MEM + 0x6800, len(text))
        elif operation == "show":
            ret = self.invoke("diagram_param_show", dev, 0, MEM + 0x6500)
        else:
            ret = self.invoke("user_input_param_override", tune)
            ret = None
        return (ret & MASK if ret is not None else None,
                self.string(MEM + 0x6500), self.read(tune + 0x50, 1),
                self.read(tune + 0x68, 4), bytes(self.uc.mem_read(MEM + 0x6400, 12)),
                self.events, self.registers)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = TuneModule(args.stock), TuneModule(args.candidate)
    cases, mismatches, differences = 0, 0, []
    for case in product(("show", "store", "override"),
                        ("default", "0x51,0x03", "51,04,52,05\n", "51", "", "invalid",
                         "100,02", "51,02,52,03,53,04,54,05,56,06,57,07,58,08"),
                        (0, 1), (0, 2, 4), (-1, 0, 2)):
        left, right = stock.scenario(case), candidate.scenario(case)
        cases += 1
        if left != right:
            mismatches += 1
            if len(differences) < 4:
                def display(v):
                    return [str(x)[:300] for x in v]
                differences.append({"case": case, "stock": display(left), "candidate": display(right)})
    print(json.dumps({"stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                      "cases": cases, "mismatch_count": mismatches, "differences": differences,
                      "limitations": ["Sysfs parsing and register services are mocked",
                                      "No real sysfs, concurrency or USB hardware tested"]}, indent=2))
    if mismatches:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
