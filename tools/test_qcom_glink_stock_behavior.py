#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the isolated stock-behavior GLINK variant with ARM64 emulation."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile
from test_qcom_glink_memshare_arm64 import GlinkModule, verify_layout, MASK


def function_bytes(path, name):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        symbol, = elf.get_section_by_name(".symtab").get_symbol_by_name(name)
        data = elf.get_section(symbol["st_shndx"]).data()
        return data[symbol["st_value"]:symbol["st_value"] + symbol["st_size"]]


def signed(value, bits):
    return value - (1 << bits) if value & (1 << (bits - 1)) else value


def check_instruction_pair(stock, candidate):
    assert len(stock) == len(candidate) and len(stock) % 4 == 0
    words = lambda b: [int.from_bytes(b[i:i+4], "little") for i in range(0, len(b), 4)]
    a, b = words(stock), words(candidate)
    diff = [i for i, (x, y) in enumerate(zip(a, b)) if x != y]
    assert len(diff) == 2 and diff[1] == diff[0] + 1, diff
    i, j = diff
    # SUB Wd,Wn,Wm versus SUBS with identical operands.
    assert a[i] & 0xffe0fc00 == 0x4b000000 and a[i] ^ b[i] == 0x20000000
    # TBNZ Wd,#31 versus B.MI, both targeting the same instruction.
    assert a[j] & 0xfff80000 == 0x37f80000
    assert a[j] & 31 == a[i] & 31
    assert b[j] & 0xff00001f == 0x54000004
    target_a = j * 4 + signed((a[j] >> 5) & 0x3fff, 14) * 4
    target_b = j * 4 + signed((b[j] >> 5) & 0x7ffff, 19) * 4
    assert target_a == target_b
    return {"instruction_offsets": [i * 4, j * 4], "branch_target": target_a,
            "difference": "SUB/TBNZ versus SUBS/B.MI"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "layout"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    layout = verify_layout(args.layout)
    name = "qcom_glink_prepare_da_for_cpu"
    pair = check_instruction_pair(function_bytes(args.stock, name), function_bytes(args.candidate, name))
    old = GlinkModule(args.stock, large_sections=True)
    new = GlinkModule(args.candidate, large_sections=True)
    deltas = (-0x1001, -33, -1, 0, 1, 15, 31, 32, 33, 0x7fffffff, 0x80000000, 0xffffffff)
    lengths = (0, 1, 2, 16, 31, 32, 33, 0xffffffff, 1 << 63, MASK - 1, MASK)
    cases = 0
    for delta, length, mapped, high in itertools.product(deltas, lengths, (False, True),
                                                         (0, 1 << 32, 1 << 63)):
        da = (0x1000 + delta + high) & MASK
        assert old.scenario(da, length, mapped) == new.scenario(da, length, mapped), (da, length, mapped)
        cases += 1
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    print(json.dumps({"stock_sha256": sha(args.stock), "candidate_sha256": sha(args.candidate),
                      "cases": cases, "match": True, "layout": layout, "instruction_pair": pair,
                      "limitations": ["DMA and locks are mocked", "No concurrent access or hardware test"]}, indent=2))


if __name__ == "__main__":
    main()
