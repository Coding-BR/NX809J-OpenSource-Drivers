#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare SCMI client lookup behavior with simulated device state."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_soc_fan_emulation import Module, MEM, MASK
from unicorn import UcError


class SCMI(Module):
    def service(self, uc, pc, size, ctx):
        raise AssertionError("Unexpected kernel service " + self.names[pc])

    def case(self, index, state):
        nodes = self.symbols["qcom_scmi_devices"]
        dev, handle = MEM + 0x1000, MEM + 0x2000
        self.put(nodes, bytes(64))
        self.put(dev, bytes(0x400))
        if index < 4:
            node = nodes + index * 16
            self.u32(node + 8, int(state != "deferred"))
            self.u64(node, dev if state in ("no_handle", "ready") else 0)
            self.u64(dev + 0x3a0, handle if state == "ready" else 0)
        ret = self.invoke("platform_get_qcom_scmi_device", index) & MASK
        default = self.invoke("get_qcom_scmi_device") & MASK if index == 0 else None
        return ret, default


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = (SCMI(path, large_sections=True) for path in (a.stock, a.candidate))
    cases = 0
    for index, state in itertools.product((0, 1, 2, 3, 5, 0xffffffff),
                                           ("deferred", "null", "no_handle", "ready")):
        left, right = stock.case(index, state), candidate.case(index, state)
        if left != right:
            raise AssertionError((index, state, left, right))
        cases += 1
    # The boundary index triggers the compiler's bounds trap in both modules.
    trapped = []
    for module in (stock, candidate):
        try:
            module.invoke("platform_get_qcom_scmi_device", 4)
        except UcError:
            trapped.append(True)
        else:
            trapped.append(False)
    if trapped != [True, True]:
        raise AssertionError(("boundary trap", trapped))
    print(json.dumps({"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                      "cases": cases, "boundary_trap_matches": True, "differences": 0,
                      "limits": ["Device layout follows stock disassembly.",
                                 "Probe and actual SCMI transfers remain untested."]}, indent=2))


if __name__ == "__main__":
    main()
