#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Inspect zlog_test resource lifetime in ARM64 emulation without kernel access."""
import argparse
import hashlib
import json
from pathlib import Path

from test_zlog_test_emulation import Module, MEM, MASK, arm


class LifetimeModule(Module):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        if name == "alloc_workqueue":
            i = self.alloc_index
            self.alloc_index += 1
            assert i < 5
            self.events.append((name, i))
            result = 0
            if i != self.fail_alloc:
                result = MEM + 0x3000 + i * 0x100
                self.queue_ids[result] = i
                self.allocated.add(i)
        elif name == "destroy_workqueue":
            i = self.queue_ids[a]
            self.allocated.discard(i)
            self.events.append((name, i))
            result = 0
        elif name == "queue_delayed_work_on":
            i = self.work_index(c)
            if not b:
                self.null_queue_calls += 1
            else:
                assert self.queue_ids[b] == i
                self.pending.add(i)
            self.events.append((name, i))
            result = int(bool(b))
        elif name == "cancel_delayed_work_sync":
            i = self.work_index(a)
            self.pending.discard(i)
            self.events.append((name, i))
            result = 1
        else:
            super().service(uc, pc, size, ctx)
            if name == "zte_misc_register_callback" and not self.fail_node:
                self.registered = True
            return
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def lifetime(self, fail_alloc=-1, fail_node=False, commands=()):
        self.events, self.queue_ids = [], {}
        self.allocated, self.pending = set(), set()
        self.alloc_index, self.null_queue_calls = 0, 0
        self.fail_alloc, self.fail_node, self.registered = fail_alloc, fail_node, False
        self.register_index, self.fail_clients, self.random = 0, 0, 1
        self.u32(self.symbols["zlog_enable_test_flag"], 0)
        init = self.invoke("init_module") & 0xffffffff
        for value in commands:
            self.register_index = 0
            self.put(MEM + 0x1000, value.encode() + b"\0")
            self.invoke("zlog_enable_test_set", MEM + 0x1000, 0)
        before = sorted(self.pending)
        if init == 0:
            self.invoke("cleanup_module")
        return {"init_return": init, "allocated_after_exit": sorted(self.allocated),
                "pending_after_exit": sorted(self.pending), "pending_before_exit": before,
                "callback_registered_after_exit": self.registered,
                "null_queue_calls": self.null_queue_calls,
                "destroy_calls": sum(e[0] == "destroy_workqueue" for e in self.events)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    stock, candidate = LifetimeModule(a.stock), LifetimeModule(a.candidate)
    cases = [
        ("disabled_exit", {}),
        ("enabled_exit", {"commands": ("1",)}),
        ("disabled_before_exit", {"commands": ("1", "0")}),
        ("registration_failure", {"fail_node": True}),
        ("allocation_failure", {"fail_alloc": 2}),
        ("allocation_failure_then_enable", {"fail_alloc": 2, "commands": ("1",)}),
    ]
    results = {}
    for name, options in cases:
        left, right = stock.lifetime(**options), candidate.lifetime(**options)
        assert left == right, (name, left, right)
        results[name] = left
    assert results["enabled_exit"]["pending_after_exit"] == list(range(5))
    assert results["disabled_before_exit"]["pending_after_exit"] == []
    assert results["disabled_exit"]["allocated_after_exit"] == list(range(5))
    assert results["disabled_exit"]["callback_registered_after_exit"]
    assert results["registration_failure"]["init_return"] == 0
    assert results["allocation_failure_then_enable"]["null_queue_calls"] == 1
    digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    print(json.dumps({"stock_sha256": digest(a.stock), "candidate_sha256": digest(a.candidate),
                      "cases": results,
                      "scope": "Mocked resources; no real scheduling, callback invocation after unload, or hardware",
                      "finding": "Neither exit destroys queues or unregisters the callback; enabled work remains pending in this model."},
                     indent=2))


if __name__ == "__main__":
    main()
