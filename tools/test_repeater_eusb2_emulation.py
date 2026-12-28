#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare NX809J eUSB2 repeater power, initialization and tuning with mocked services."""
import argparse
import hashlib
import json
from itertools import product
from pathlib import Path

from test_soc_fan_emulation import Module, MEM, MASK, arm


class RepeaterModule(Module):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name in ("_dev_err", "_dev_info", "_printk", "mutex_lock", "mutex_unlock"):
            pass
        elif name in ("regulator_set_load", "regulator_set_voltage",
                      "regulator_enable", "regulator_disable"):
            args = (a - MEM, b & 0xffffffff, c & 0xffffffff) if name == "regulator_set_voltage" else (
                (a - MEM, b & 0xffffffff) if name == "regulator_set_load" else (a - MEM,))
            self.events.append((name, *args))
            if self.regulator_index == self.fail_at:
                result = -5
            elif name == "regulator_set_load":
                result = self.load_result
            self.regulator_index += 1
        elif name in ("regmap_bulk_read", "regmap_bulk_write", "regmap_update_bits_base"):
            address = b & 0xffffffff
            if name == "regmap_bulk_read":
                count = d & 0xffffffff
                if address == 0x108:
                    self.status_reads += 1
                    value = 0x80 if self.status_reads >= self.ready_after else 0
                else:
                    value = self.registers.get(address, address & 255)
                result = -5 if self.regmap_index == self.fail_at else 0
                if not result:
                    self.put(c, bytes([value]) * count)
                self.events.append((name, address, count, result, value if not result else None))
            elif name == "regmap_bulk_write":
                count = d & 0xffffffff
                data = bytes(uc.mem_read(c, count))
                result = -5 if self.regmap_index == self.fail_at else 0
                if not result:
                    self.registers[address] = data[0]
                self.events.append((name, address, data.hex(), result))
            else:
                mask, value = c & 0xffffffff, d & 0xffffffff
                result = -5 if self.regmap_index == self.fail_at else 0
                if not result:
                    old = self.registers.get(address, 0)
                    self.registers[address] = (old & ~mask) | (value & mask)
                self.events.append((name, address, mask, value, result))
            self.regmap_index += 1
        elif name == "usleep_range_state":
            self.events.append((name, a, b, c & 0xffffffff))
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def setup(self, case):
        self.events, self.registers = [], {}
        self.regulator_index = self.regmap_index = self.status_reads = 0
        er, tune, ops = MEM + 0x2000, MEM + 0x4000, MEM + 0x5000
        self.put(er, bytes(0xb8))
        self.put(tune, bytes(0x70))
        self.u64(er, MEM + 0x7000)
        self.u64(er + 0x58, MEM + 0x7100)
        self.put(er + 0x60, (0x100).to_bytes(2, "little"))
        self.u64(er + 0x68, MEM + 0x7200)
        self.u64(er + 0x70, MEM + 0x7300)
        self.byte(er + 0x78, case.get("powered", 0))
        self.u32(er + 0x10, case.get("host", 0))
        self.put(er + 0x88, bytes([0xff]) * 12)
        if case.get("tune_values"):
            for i, value in enumerate(case["tune_values"]):
                self.byte(er + 0x88 + i, value)
        if case.get("sequences"):
            self.u64(er + 0x98, MEM + 0x6000)
            self.u64(er + 0xa0, MEM + 0x6100)
            self.byte(er + 0xa8, 4)
            self.byte(er + 0xa9, 2)
            for address, values in ((MEM + 0x6000, (0x11, 0x61, 0x22, 0x62)),
                                    (MEM + 0x6100, (0x33, 0x63))):
                for i, v in enumerate(values):
                    self.u32(address + i * 4, v)
        if case.get("override"):
            self.u64(er + 0xb0, tune)
            self.u64(tune, er)
            self.u64(tune + 8, ops)
            self.u64(ops, self.symbols["eusb2_repeater_reg_read"])
            self.u64(ops + 8, self.symbols["eusb2_repeater_reg_write"])
            self.u64(tune + 0x60, MEM + 0x6200)
            self.put(MEM + 0x6200, bytes((0x51, 3, 0x52, 4)))
            self.u32(tune + 0x68, 4)
            self.byte(tune + 0x50, case.get("default", 0))
        return er

    def scenario(self, case):
        self.fail_at = case["fail"]
        self.load_result = case.get("load_result", 0)
        self.ready_after = case.get("ready_after", 1)
        er = self.setup(case)
        op = case["op"]
        if op == "power":
            ret = self.invoke("eusb2_repeater_power", er, case["on"])
        elif op == "reset":
            ret = self.invoke("eusb2_repeater_reset", er, case["on"])
        elif op == "version":
            ret = self.invoke("eusb2_repeater_get_version", er)
        else:
            ret = self.invoke("eusb2_repeater_init", er)
        return ret & 0xffffffff, self.read(er + 0x78, 1), self.events, self.registers


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = RepeaterModule(args.stock), RepeaterModule(args.candidate)
    scenarios = []
    for powered, on, fail, load in product((0, 1), (0, 1), range(-1, 14), (0, 1)):
        scenarios.append(dict(op="power", powered=powered, on=on, fail=fail, load_result=load))
    for on, fail in product((0, 1), range(-1, 3)):
        scenarios.append(dict(op="reset", on=on, fail=fail))
    scenarios.append(dict(op="version", fail=-1))
    for host, override, default, sequences, ready, fail in product(
            (0, 1), (0, 1), (0, 1), (0, 1), (1, 3, 6), (-1, 0, 2, 20)):
        for values in ([], [0, 15, 7, 7, 7, 3, 3, 7, 3, 3, 3, 3], [255, 1, 8, 0, 8, 4]):
            scenarios.append(dict(op="init", host=host, override=override, default=default,
                                  sequences=sequences, ready_after=ready, fail=fail,
                                  tune_values=values))
    mismatches, differences = 0, []
    for case in scenarios:
        left, right = stock.scenario(case), candidate.scenario(case)
        if left != right:
            mismatches += 1
            if len(differences) < 5:
                differences.append({"case": case, "stock": left, "candidate": right})
    print(json.dumps({"stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                      "cases": len(scenarios), "mismatch_count": mismatches,
                      "differences": differences,
                      "limitations": ["Regulators, register access and delays are mocked",
                                      "Probe, sysfs and physical USB are not tested"]}, indent=2))
    if mismatches:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
