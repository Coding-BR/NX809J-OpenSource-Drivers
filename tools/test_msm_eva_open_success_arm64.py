#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare EVA session initialization with kernel services modeled in ARM64 emulation."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from unicorn import UC_HOOK_CODE
from test_fastrpc_send_arm64 import load_layout
from test_msm_eva_open_initial_arm64 import OpenModule, DRIVER, CORE
from test_soc_fan_emulation import MEM, MASK, arm

TASK = MEM + 0x40000
INST = MEM + 0x60000


class SuccessModule(OpenModule):
    def __init__(self, path):
        super().__init__(path)
        self.uc.mem_map(TASK, 0x10000)
        self.uc.mem_map(INST, 0x10000)
        self.internal = {}
        for name in ("msm_cvp_session_init", "msm_cvp_comm_try_state", "msm_cvp_debugfs_init_inst"):
            addr = self.symbols[name]
            self.internal[addr] = name
            self.uc.hook_add(UC_HOOK_CODE, self.internal_service, begin=addr, end=addr)

    def ret(self, uc, value=0):
        uc.reg_write(arm.UC_ARM64_REG_X0, value & MASK)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def internal_service(self, uc, pc, size, ctx):
        name = self.internal[pc]
        assert self.x(0) == INST
        self.events.append((name, self.x(1) & 0xffffffff) if name == "msm_cvp_comm_try_state" else (name,))
        self.ret(uc)

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        if name in ("__kmalloc_noprof", "__kmalloc_cache_noprof", "__kmalloc_large_noprof",
                    "__kmalloc", "kmalloc"):
            self.events.append(("allocate",))
            self.put(INST, bytes(self.layout["inst_size"]))
            self.ret(uc, INST)
        elif name in ("mutex_lock", "mutex_unlock", "__mutex_init", "__init_waitqueue_head",
                      "__raw_spin_lock_init", "raw_spin_lock_init", "__init_swait_queue_head"):
            self.events.append((name,))
            self.ret(uc)
        elif name == "strnlen":
            self.ret(uc, min(len(self.string(self.x(0))), self.x(1)))
        elif name == "memcpy":
            dst, src, size = (self.x(i) for i in range(3))
            self.put(dst, bytes(uc.mem_read(src, size)))
            self.ret(uc, dst)
        elif name in ("strscpy", "sized_strscpy"):
            dst, src, size = (self.x(i) for i in range(3))
            data = self.string(src)
            assert size > 0
            self.put(dst, data[:size - 1] + b"\0")
            self.events.append(("copy_name",))
            self.ret(uc, len(data) if len(data) < size else -7)
        else:
            super().service(uc, pc, size, ctx)

    def scenario_success(self, l, session, qos, name):
        self.layout, self.events = l, []
        self.put(DRIVER, bytes(0x1000))
        self.put(CORE, bytes(l["core_size"]))
        self.put(TASK, bytes(l["task_size"]))
        self.u64(self.symbols["cvp_driver"], DRIVER)
        self.u64(DRIVER + l["drv_core"], CORE)
        self.byte(self.symbols["msm_cvp_auto_pil"], 1)
        self.u32(self.symbols["msm_cvp_debug"], 0)
        self.u32(self.symbols["nr_insts"], 0)
        self.u32(TASK + l["task_pid"], 123)
        self.u32(TASK + l["task_tgid"], 100)
        self.put(TASK + l["task_comm"], name + b"\0")
        head = CORE + l["core_instances"]
        self.u64(head, head)
        self.u64(head + 8, head)
        self.u32(CORE + l["max_secure"], 1)
        self.u32(CORE + l["core_qos"], qos)
        result = self.invoke("msm_cvp_open", session, TASK)
        assert result == INST
        node = INST + l["inst_list"]
        assert self.read(head, 8) == node and self.read(head + 8, 8) == node
        assert self.read(node, 8) == head and self.read(node + 8, 8) == head
        assert self.read(INST + l["inst_core"], 8) == CORE
        assert self.read(INST + l["inst_session"], 4) == session
        assert self.read(INST + l["inst_state"], 4) == l["inst_state_initial"]
        assert self.read(INST + l["inst_kref"], 4) == 1
        assert self.read(INST + l["inst_qos"], 4) == qos
        assert self.read(self.symbols["nr_insts"], 4) == 1
        assert self.string(INST + l["inst_name"]) == name[:l["name_len"] - 1]
        return tuple(self.events)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for n in ("stock", "candidate", "layout"):
        p.add_argument("--" + n, type=Path, required=True)
    a = p.parse_args()
    l = load_layout(a.layout)
    assert l["core_size"] <= 0x10000 and l["inst_size"] <= 0x10000 and l["task_size"] <= 0x10000
    stock, candidate = (SuccessModule(p) for p in (a.stock, a.candidate))
    count = 0
    for session, qos, name in itertools.product((1, 2, l["boot"], 4), (0, 50, 1000),
                                                 (b"app", b"eva-session")):
        old, new = (m.scenario_success(l, session, qos, name) for m in (stock, candidate))
        assert old == new, ((session, qos, name), old, new)
        count += 1
    print(json.dumps({"cases": count, "match": True, "layout": l,
                      "stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                      "scope": "Successful open with modeled allocation, locks, session state and debugfs. No hardware or concurrency."},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
