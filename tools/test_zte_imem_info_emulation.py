#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare IMEM board and DDR readers with modeled device-tree and MMIO services."""
import argparse
import hashlib
from itertools import product
import json
from pathlib import Path
import re

from unicorn import arm64_const as arm
from test_soc_fan_emulation import Module, MEM, MASK

NAMES = ("qcom,msm-imem-board-id", "qcom,msm-imem-ddr_memory_manufacture",
         "qcom,msm-imem-ddr_memory_type", "qcom,msm-imem-ddr_memory_size")
NODES, MAPPINGS = MEM + 0x4000, MEM + 0x2000


class Imem(Module):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name == "_printk":
            pass
        elif name == "of_find_compatible_node":
            compatible = self.string(c).decode()
            index = NAMES.index(compatible)
            self.events.append(("find", compatible))
            if self.values[index] is not None:
                result = NODES + index * 0x100
        elif name == "of_iomap":
            index = (a - NODES) // 0x100
            assert 0 <= index < len(NAMES) and b == 0
            self.events.append(("map", NAMES[index]))
            if index not in self.fail_map:
                result = MAPPINGS + index * 0x100
                self.u32(result, self.values[index])
        elif name == "iounmap":
            index = (a - MAPPINGS) // 0x100
            assert 0 <= index < len(NAMES)
            self.unmaps.append(NAMES[index])
        elif name == "seq_printf":
            fmt = self.string(b)
            args = []
            for i, match in enumerate(re.finditer(rb"%[sdixu%]", fmt)):
                code = match.group()[-1:]
                if code == b"%":
                    continue
                value = self.x(2 + len(args))
                if code == b"s":
                    value = self.string(value)
                elif code in (b"d", b"i"):
                    value &= 0xffffffff
                    if value & 0x80000000:
                        value -= 1 << 32
                else:
                    value &= 0xffffffff
                args.append(value)
            self.output += fmt % tuple(args)
        else:
            raise AssertionError("Unexpected service: " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def read_case(self, fn, values, fail_map):
        self.values, self.fail_map = values, fail_map
        self.events, self.unmaps, self.output = [], [], b""
        result = self.invoke(fn, MEM + 0x6000, 0)
        # Mapping cleanup is a deliberate candidate improvement.
        return result & 0xffffffff, self.output, self.events


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "output"):
        parser.add_argument("--" + name, type=Path, required=name != "output")
    parser.add_argument("--extended", action="store_true",
                        help="Exercise ID ranges, size boundaries and missing/mapping failures")
    args = parser.parse_args()
    stock, candidate = Imem(args.stock), Imem(args.candidate)
    cases = [(tuple(v), set()) for v in (
        (0, 1, 8, 16384), (42, 255, 9, 8192), (0xffffffff, 0, 1, 0),
        (0x80000000, 14, 0, 32768), (None, None, None, None),
        (7, None, 6, 2049), (None, 3, None, None))]
    cases += [((123, 6, 7, 16384), {i}) for i in range(len(NAMES))]
    if args.extended:
        # Exercise all byte-sized manufacturer and memory-type IDs independently.
        cases += [((17, value, 8, 16384), set()) for value in range(256)]
        cases += [((17, 1, value, 16384), set()) for value in range(256)]
        boundary = (0, 1, 1023, 1024, 1025, 2047, 2048, 4095, 4096,
                    0x7fffffff, 0x80000000, 0xfffffbff, 0xfffffc00, 0xffffffff)
        cases += [((value, 1, 8, 16384), set()) for value in boundary]
        cases += [((17, 1, 8, value), set()) for value in boundary]
        # Each node can be present, absent, or present with a failed mapping.
        for states in product(range(3), repeat=len(NAMES)):
            values = tuple(None if state == 1 else value
                           for state, value in zip(states, (17, 1, 8, 16384)))
            failed = {i for i, state in enumerate(states) if state == 2}
            cases.append((values, failed))
    failures = []
    count = 0
    for values, failed in cases:
        for fn in ("request_board_id", "board_id_read_proc", "ddr_id_read_proc"):
            count += 1
            left = stock.read_case(fn, values, failed)
            right = candidate.read_case(fn, values, failed)
            if left != right:
                failures.append({"function": fn, "values": values, "failed_maps": sorted(failed),
                                 "stock": repr(left), "candidate": repr(right)})
            mapped = [value for op, value in candidate.events if op == "map" and NAMES.index(value) not in failed]
            if candidate.unmaps != mapped:
                failures.append({"function": fn, "cleanup_mismatch": True})
    report = {"stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
              "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
              "cases": count, "differences": failures,
              "scope": "Board and DDR read paths with modeled DT/MMIO and seq_printf. Logs ignored; candidate unmaps successful mappings."}
    if args.extended:
        report["extended"] = True
        report["scope"] += " Includes byte-sized IDs, 32-bit boundaries and all node/map failure combinations."
    text = json.dumps(report, indent=2) + "\n"
    if args.output:
        args.output.write_text(text)
    print(text, end="")
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
