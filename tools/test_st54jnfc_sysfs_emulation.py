#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare ST21NFC sysfs output and address writes under mocked kernel services."""
import argparse
import hashlib
import json
import re
from itertools import product
from pathlib import Path

from test_soc_fan_emulation import Module, MEM, MASK, arm


class SysfsModule(Module):
    def string(self, addr):
        result = bytearray()
        for i in range(8192):
            c = self.uc.mem_read(addr + i, 1)[0]
            if not c:
                return bytes(result)
            result.append(c)
        raise AssertionError("Unterminated test string")

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name in ("_printk", "mutex_lock", "mutex_unlock", "__check_object_size"):
            pass
        elif name == "ktime_get_with_offset":
            result = 123456000000
        elif name == "kstrtoll":
            try:
                value = int(self.string(a).strip(), b & 0xffffffff)
                if not -(1 << 63) <= value < (1 << 63):
                    raise ValueError()
                self.u64(c, value)
            except ValueError:
                result = -22
        elif name == "scnprintf":
            fmt = self.string(c).decode()
            args = [self.x(i) for i in range(3, 8)]
            sp = uc.reg_read(arm.UC_ARM64_REG_SP)
            arg_index = 0

            def convert(match):
                nonlocal arg_index
                spec = match.group(0)
                if spec == "%%":
                    return "%"
                value = args[arg_index] if arg_index < 5 else self.read(sp + (arg_index - 5) * 8, 8)
                arg_index += 1
                if spec.endswith("s"):
                    value = self.string(value).decode()
                elif not "ll" in spec:
                    value &= 0xffffffff
                return spec.replace("ll", "") % value

            output = re.sub(r"%%|%[-+ #0]*[0-9]*(?:\.[0-9]+)?(?:ll|l)?[xuds]", convert, fmt).encode()
            output = output[:max(0, b - 1)]
            self.put(a, output + b"\0")
            result = len(output)
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def scenario(self, case):
        op, state, initialized, text = case
        device, dev, client, buf = (MEM + x for x in (0x1000, 0x2000, 0x3000, 0x5000))
        self.put(dev, bytes(0x3d8))
        self.put(client, bytes(0x400))
        device = client + 0x20
        self.put(buf, text.encode() + b"\0" + bytes(4096))
        self.u64(device + 0x98, dev)
        self.u64(dev + 0xa8, client)
        self.put(client + 2, (0x28).to_bytes(2, "little"))
        self.u32(dev + 0x2f0, state)
        if initialized:
            for off in range(0x228, 0x2c8, 8):
                self.u64(dev + off, off * 2)
        if op == "store":
            ret = self.invoke("i2c_addr_store", device, 0, buf, len(text))
        else:
            ret = self.invoke(op, device, 0, buf)
        return (ret & MASK, self.string(buf).decode(), self.read(client + 2, 2),
                bytes(self.uc.mem_read(dev + 0x2f0, 0xa8)).hex())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = SysfsModule(args.stock), SysfsModule(args.candidate)
    cases, mismatches, differences = 0, 0, []
    for case in product(("i2c_addr_show", "version_show", "power_stats_show", "store"),
                        range(3), (0, 1), ("", "42", "-1", "65537\n", "invalid")):
        left, right = stock.scenario(case), candidate.scenario(case)
        cases += 1
        if left != right:
            mismatches += 1
            if len(differences) < 5:
                differences.append({"case": case, "stock_return": left[0], "candidate_return": right[0],
                                    "stock_output": left[1], "candidate_output": right[1],
                                    "state_equal": left[2:] == right[2:]})
    print(json.dumps({"stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                      "cases": cases, "mismatch_count": mismatches, "differences": differences,
                      "limitations": ["Kernel formatting, parsing and clock services are mocked",
                                      "No live sysfs tested"]}, indent=2))
    if mismatches:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
