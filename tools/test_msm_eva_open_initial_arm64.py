#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare early, non-allocating MSM EVA session-open paths in ARM64 emulation."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_fastrpc_send_arm64 import load_layout
from test_soc_fan_emulation import Module, MEM, arm

DRIVER = MEM + 0x1000
CORE = MEM + 0x20000


class OpenModule(Module):
    def __init__(self, path):
        super().__init__(path, large_sections=True)
        self.uc.mem_map(CORE, 0x10000)
        self.events = []

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        if name not in ("_printk", "printk"):
            raise AssertionError("Unexpected service on early path: " + name)
        self.events.append(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, 0)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def scenario(self, layout, core_present, auto, session, debug):
        self.events = []
        self.put(DRIVER, bytes(0x1000))
        self.put(CORE, bytes(layout["core_size"]))
        self.u64(self.symbols["cvp_driver"], DRIVER)
        self.u64(DRIVER + layout["drv_core"], CORE if core_present else 0)
        self.byte(self.symbols["msm_cvp_auto_pil"], auto)
        self.u32(self.symbols["msm_cvp_debug"], debug)
        self.u32(self.symbols["msm_cvp_debug_out"], 0)
        result = self.invoke("msm_cvp_open", session, 0)
        unchanged = bytes(self.uc.mem_read(CORE, layout["core_size"])) == bytes(layout["core_size"])
        return result, unchanged, tuple(self.events)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "layout"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    layout = load_layout(a.layout)
    assert {"drv_core", "boot", "core_size"} <= set(layout)
    assert layout["drv_core"] < 0x1000 and layout["core_size"] <= 0x10000
    stock, candidate = (OpenModule(path) for path in (a.stock, a.candidate))
    cases = 0
    for core, auto, session, debug in itertools.product(
        (False, True), (False, True), (0, 1, 2, layout["boot"], 4, 5), (0, 1, 0x2000, 0x2001)
    ):
        # Stop before allocation. Only absent core or disabled boot sessions are covered.
        if core and (auto or session != layout["boot"]):
            continue
        old, new = (m.scenario(layout, core, auto, session, debug) for m in (stock, candidate))
        assert old == new and old[0] == 0 and old[1], ((core, auto, session, debug), old, new)
        cases += 1
    print(json.dumps({"cases": cases, "layout": layout, "match": True,
                      "stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                      "scope": "Early null-core and disabled boot-session paths only. No hardware or allocation tested."},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
