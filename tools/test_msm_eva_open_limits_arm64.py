#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare empty-session limits and allocation failure in ARM64 EVA open."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_fastrpc_send_arm64 import load_layout
from test_msm_eva_open_initial_arm64 import OpenModule, DRIVER, CORE
from test_soc_fan_emulation import arm


class LimitModule(OpenModule):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        if name in ("mutex_lock", "mutex_unlock"):
            self.events.append(name)
        elif name in ("__kmalloc_noprof", "__kmalloc_cache_noprof", "__kmalloc", "kmalloc", "__kmalloc_large_noprof"):
            self.events.append("allocation_failed")
            uc.reg_write(arm.UC_ARM64_REG_X0, 0)
        else:
            return super().service(uc, pc, size, ctx)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def limit_scenario(self, l, auto, session, secure_limit):
        self.events = []
        self.put(DRIVER, bytes(0x1000))
        self.put(CORE, bytes(l["core_size"]))
        self.u64(self.symbols["cvp_driver"], DRIVER)
        self.u64(DRIVER + l["drv_core"], CORE)
        self.byte(self.symbols["msm_cvp_auto_pil"], auto)
        self.u32(self.symbols["msm_cvp_debug"], 0)
        head = CORE + l["core_instances"]
        self.u64(head, head)
        self.u64(head + 8, head)
        self.u32(CORE + l["max_inst"], 99)
        self.u32(CORE + l["max_secure"], secure_limit)
        result = self.invoke("msm_cvp_open", session, 0)
        return (result, self.read(CORE + l["max_inst"], 4),
                self.read(CORE + l["max_secure"], 4), tuple(self.events))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for n in ("stock", "candidate", "layout"):
        p.add_argument("--" + n, type=Path, required=True)
    a = p.parse_args()
    l = load_layout(a.layout)
    assert l["core_size"] <= 0x10000
    for n in ("core_instances", "max_inst", "max_secure"):
        assert 0 <= l[n] < l["core_size"] - 16
    stock, candidate = (LimitModule(p) for p in (a.stock, a.candidate))
    count = 0
    for auto, session, limit in itertools.product((False, True), (1, 2, l["boot"], 4), (0, 1, 32)):
        old, new = (m.limit_scenario(l, auto, session, limit) for m in (stock, candidate))
        assert old == new, ((auto, session, limit), old, new)
        assert old[0] == 0 and old[2] == limit
        if not auto and session == l["boot"]:
            assert old[1] == 99 and not old[3]
        else:
            assert old[1] == l["max_supported"]
            assert ("allocation_failed" in old[3]) == bool(limit)
        count += 1
    print(json.dumps({"cases": count, "layout": l, "match": True,
                      "stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                      "scope": "Empty instance list, secure limit and allocation failure. Locks are modeled. No hardware or successful allocation."},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
