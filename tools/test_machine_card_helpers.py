#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare machine card helper behavior with simulated stock field layouts."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import struct

from test_machine_index import CODE, INPUT, STACK, STOP, STOCK_SHA, Runner, load_function, arm


def execute(runner, a, b=0):
    uc = runner.uc
    uc.reg_write(arm.UC_ARM64_REG_X0, a)
    uc.reg_write(arm.UC_ARM64_REG_X1, b)
    uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
    uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0xff0)
    uc.emu_start(CODE, STOP, count=200)
    if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
        raise AssertionError("Helper did not return")
    return uc.reg_read(arm.UC_ARM64_REG_X0)


def put(runner, addr, value):
    runner.uc.mem_write(addr, struct.pack("<Q", value))


def get(runner, addr):
    return struct.unpack("<Q", runner.uc.mem_read(addr, 8))[0]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "output"):
        p.add_argument("--" + name, required=True, type=Path)
    p.add_argument("--candidate-module", action="store_true", help="Test the full diagnostic module")
    a = p.parse_args()
    if hashlib.sha256(a.stock.read_bytes()).hexdigest() != STOCK_SHA:
        raise SystemExit("Unexpected stock module")
    names = ("msm_audio_ssr_compare", "msm_common_get_pdata", "msm_common_set_pdata")
    candidate_names = names if a.candidate_module else ("nx809j_test_ssr_compare", names[1], names[2])
    old = [Runner(load_function(a.stock, n)) for n in names]
    new = [Runner(load_function(a.candidate, n)) for n in candidate_names]
    rng = random.Random(8850)
    cases = []
    nodes = [0, 0x123400, 0x123408, 0x567800]
    for node in nodes:
        for requested in nodes:
            for runner in (old[0], new[0]):
                put(runner, INPUT + 0x2e8, node)
            values = [execute(r, INPUT, requested) & 0xffffffff for r in (old[0], new[0])]
            want = int(bool(node) and node == requested)
            if values != [want, want]:
                raise AssertionError(("compare", node, requested, values))
            cases.append(["compare", node, requested])
    for present in (False, True):
        for _ in range(32):
            previous, value = rng.getrandbits(48), rng.getrandbits(48)
            for i, operation in ((1, "get"), (2, "set")):
                values = []
                for runner in (old[i], new[i]):
                    pdata = INPUT + 0x800 if present else 0
                    put(runner, INPUT + 0x310, pdata)
                    put(runner, INPUT + 0x808, previous)
                    result = execute(runner, INPUT, value)
                    values.append((result if i == 1 else None,
                                   get(runner, INPUT + 0x310), get(runner, INPUT + 0x808)))
                want = ((previous if present else 0) if i == 1 else None,
                        INPUT + 0x800 if present else 0,
                        value if present and i == 2 else previous)
                if values != [want, want]:
                    raise AssertionError((operation, present, values, want))
                cases.append([operation, present, previous, value])
    report = {
        "stock_sha256": STOCK_SHA,
        "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
        "candidate_kind": "module" if a.candidate_module else "fixture",
        "compared_cases": len(cases),
        "inputs_sha256": hashlib.sha256(json.dumps(cases).encode()).hexdigest(),
        "scope": "Three card helpers only. Field offsets are modeled from the stock binary. No device test.",
    }
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
