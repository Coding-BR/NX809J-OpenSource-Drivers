#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Differential ARM64 checks of reboot-extension formatting and bounded buffer writes."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import random

from test_zte_reboot_ext_emulation import Module


def corpus():
    conversions = (b"s", b"d", b"u", b"x", b"p", b"pK", b"pS", b"c",
                   b"n", b"z", b"lu", b"llu", b"%", b"", b"*s", b".*s")
    flags = (b"", b"0", b"-", b"+", b"#", b" ", b"08", b"10", b".4", b"*")
    yield None
    yield b""
    for flag, conv in itertools.product(flags, conversions):
        for suffix in (b"", b" %s", b" %d %s", b" %%"):
            yield b"%" + flag + conv + suffix
    rng = random.Random(809)
    tokens = (b"%", b"s", b"d", b"x", b"p", b"l", b"z", b"*", b".",
              b"0", b"#", b" ", b"-", b"1", b"2", b"a", b"%%")
    for _ in range(20000):
        yield b"".join(rng.choice(tokens) for _ in range(rng.randrange(1, 40)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    stock, candidate = Module(a.stock, 160), Module(a.candidate, 168)
    count = different = 0
    examples = []
    for fmt in corpus():
        for null_index in (False, True):
            old, new = stock.count_case(fmt, null_index), candidate.count_case(fmt, null_index)
            count += 1
            if old != new:
                different += 1
                if len(examples) < 40:
                    examples.append({"format": repr(fmt), "null_index": null_index,
                                     "stock": [old[0], old[1].hex()],
                                     "candidate": [new[0], new[1].hex()]})
    rng = random.Random(812)
    fill_count = fill_different = 0
    fill_examples = []
    def string():
        if rng.randrange(8) == 0:
            return None
        return bytes(rng.randrange(32, 127) for _ in range(rng.randrange(41)))
    for _ in range(10000):
        first, fmt = string(), string()
        offset, length = rng.randrange(33), rng.randrange(49)
        old = stock.fill_case(first, fmt, offset, length)
        new = candidate.fill_case(first, fmt, offset, length)
        fill_count += 1
        if old != new:
            fill_different += 1
            if len(fill_examples) < 20:
                fill_examples.append({"first": repr(first), "format": repr(fmt),
                                      "offset": offset, "length": length})
    sha = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    print(json.dumps({"scope": "ARM64 emulation of count_format_args and bounded fill_nvmem_buf",
                      "stock_sha256": sha(a.stock), "candidate_sha256": sha(a.candidate),
                      "seed": 809, "cases": count, "differences": different,
                      "examples": examples, "fill_seed": 812, "fill_cases": fill_count,
                      "fill_differences": fill_different, "fill_examples": fill_examples}, indent=2))


if __name__ == "__main__":
    main()
