#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the linked IPA late-init module with mocked ARM64 providers."""
import argparse
from itertools import product
import json
from pathlib import Path

from unicorn import arm64_const as arm
from test_soc_fan_emulation import Module, MEM, MASK


class Ipa(Module):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d, e = (self.x(i) for i in range(5))
        result = 0
        if name == "ipa3_wwan_platform_driver_register":
            self.events.append((name,))
            result = self.wwan
        elif name == "rndis_ipa_init_module":
            self.events.append((name,))
            result = self.rndis
        elif name in ("ipa3_wwan_cleanup", "rndis_ipa_cleanup_module"):
            self.events.append((name,))
        elif name == "ipc_log_string":
            self.events.append((name, a, self.string(b), self.string(c),
                                d & 0xffffffff, e & 0xffffffff))
        elif name == "_printk":
            self.events.append((name, self.string(a), self.string(b),
                                c & 0xffffffff, d & 0xffffffff))
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def run(self, present, low, high, wwan, rndis):
        self.events = []
        self.wwan, self.rndis = wwan, rndis
        p = MEM + 0x1000
        self.put(p, bytes(0x8600))
        self.u64(self.externals["ipa3_ctx"], p if present else 0)
        self.u64(p + 0x8568, MEM + 0x2000 if high else 0)
        self.u64(p + 0x8570, MEM + 0x3000 if low else 0)
        rc = self.invoke("init_module") & 0xffffffff
        self.invoke("cleanup_module")
        return rc, list(self.events)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = Ipa(args.stock, True), Ipa(args.candidate, True)
    count = 0
    for case in product(range(2), range(2), range(2), (0, -5, 1), (0, -12, 1)):
        a, b = stock.run(*case), candidate.run(*case)
        if a != b:
            raise AssertionError(f"{case}: {a} != {b}")
        count += 1
    print(json.dumps({"cases": count, "match": True,
                      "scope": "linked ARM64 init and cleanup with mocked IPA and logging"}, indent=2))


if __name__ == "__main__":
    main()
