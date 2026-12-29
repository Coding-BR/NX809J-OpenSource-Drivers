#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare sensor sysfs callbacks with modeled kernel helpers."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import re

from unicorn import arm64_const as arm
from test_soc_fan_emulation import Module, MEM, MASK

DEV, DATA, BUF = MEM + 0x1000, MEM + 0x2000, MEM + 0x3000
FIELDS = tuple(f"{sensor}_{field}" for sensor in ("accel", "gyro")
               for field in ("enable", "x_axial", "y_axial", "z_axial"))


class Sensor(Module):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c = (self.x(i) for i in range(3))
        result = 0
        if name == "_printk":
            pass
        elif name in ("mutex_lock", "mutex_unlock"):
            self.events.append(name)
        elif name == "sprintf":
            assert self.string(b) == b"%d\n"
            value = c & 0xffffffff
            if value & 0x80000000:
                value -= 1 << 32
            output = f"{value}\n".encode()
            self.put(a, output + b"\0")
            result = len(output)
        elif name == "kstrtoint":
            assert b == 0
            value = self.string(a)
            match = re.fullmatch(rb"([+-]?)(0[xX][0-9a-fA-F]+|0[0-7]*|[1-9][0-9]*)\n?", value)
            if not match:
                result = -22
            else:
                digits = match[2]
                base = 16 if digits.lower().startswith(b"0x") else 8 if digits.startswith(b"0") else 10
                number = int(digits, base) * (-1 if match[1] == b"-" else 1)
                if not -(1 << 31) <= number < (1 << 31):
                    result = -34
                else:
                    self.u32(c, number)
        else:
            raise AssertionError("Unexpected service: " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def callback(self, field, operation, level, value):
        self.events = []
        self.put(DATA, bytes(96))
        self.byte(DATA + 64, 1)
        self.byte(DATA + 80, 1)
        for offset, initial in ((68, 11), (72, 22), (76, 33), (84, 44), (88, 55), (92, 66)):
            self.u32(DATA + offset, initial)
        self.u64(DEV + 0x98, DATA)
        self.u32(self.symbols["SENSORS_SENS_LOG_LEVEL"], level)
        self.put(BUF, bytes(256))
        if operation == "show":
            result = self.invoke(field + "_show", DEV, 0, BUF)
            output = self.string(BUF)
        else:
            self.put(BUF, value + b"\0")
            result = self.invoke(field + "_store", DEV, 0, BUF, len(value))
            output = b""
        return result, output, bytes(self.uc.mem_read(DATA, 96)), self.events


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    p.add_argument("--output", type=Path)
    a = p.parse_args()
    stock, candidate = Sensor(a.stock), Sensor(a.candidate)
    values = (b"0", b"1", b"2", b"199", b"200", b"201", b"-1", b"0x10\n",
              b"010", b"", b"bad", b"2147483648", b"-2147483648")
    failures = []
    count = 0
    for field, level in itertools.product(FIELDS, (-1, 0, 1, 2, 3)):
        for operation, value in [("show", b""), *(("store", v) for v in values)]:
            count += 1
            left = stock.callback(field, operation, level, value)
            right = candidate.callback(field, operation, level, value)
            if left != right:
                failures.append({"field": field, "operation": operation, "level": level,
                                 "value": value.decode("ascii")})
    report = {"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
              "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              "cases": count, "differences": failures,
              "scope": "Selected sysfs callbacks with modeled parsing, formatting and mutexes. Logs are ignored."}
    text = json.dumps(report, indent=2) + "\n"
    if a.output:
        a.output.write_text(text)
    print(text, end="")
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
