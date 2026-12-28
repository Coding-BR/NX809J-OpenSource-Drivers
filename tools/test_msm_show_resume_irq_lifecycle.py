#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Exercise reconstructed probe/teardown with mocked kernel resources."""
import argparse
import hashlib
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile
from unicorn import arm64_const as arm
from test_msm_show_resume_irq import Module, MEM, STACK, STOP, MASK


class Lifecycle(Module):
    def __init__(self, path):
        self.lifecycle = False
        super().__init__(path, True)
        with path.open("rb") as stream:
            elf = ELFFile(stream)
            table = elf.get_section_by_name(".symtab")
            for name in ("msm_show_resume_probe", "msm_show_resume_remove"):
                sym, = table.get_symbol_by_name(name)
                self.fn[name] = 0x100000 + sym["st_shndx"] * 0x10000 + sym["st_value"]
        self.lifecycle = True
        self.resources = set()
        self.hooks = set()
        self.pending_sync = False
        self.events = []

    def service(self, uc, pc, size, ctx):
        if not self.lifecycle:
            return super().service(uc, pc, size, ctx)
        name = self.stub_names[pc]
        x = [self.x(i) for i in range(3)]
        r = self.resources
        result = 0
        event = name
        if name == "class_register":
            assert not r
            result = -5 if self.fail == "class" else 0
            if not result:
                r.add("class")
            self.class_ptr = x[0]
        elif name == "device_create":
            assert "class" in r and x[0] == self.class_ptr and x[2] == 0
            result = -12 if self.fail == "device" else MEM + 0xa000
            if result > 0:
                r.add("device")
        elif name == "alloc_workqueue":
            assert "device" in r
            result = 0 if self.fail == "queue" else MEM + 0xb000
            if result:
                r.add("queue")
        elif name == "sysfs_create_group":
            assert {"device", "queue"} <= r
            self.group_ptr = x[0]
            result = -5 if self.fail == "sysfs" else 0
            if not result:
                r.add("sysfs")
        elif name == "of_iomap":
            assert "sysfs" in r
            result = 0 if self.fail == "map" else MEM + 0x9000
            if result:
                r.add("map")
        elif name in ("tracepoint_probe_register", "tracepoint_probe_register_prio"):
            assert "map" in r
            hook = self.stub_names[x[0]]
            event += ":" + hook
            result = -5 if self.fail == hook else 0
            if not result:
                assert hook not in self.hooks
                self.hooks.add(hook)
        elif name == "tracepoint_probe_unregister":
            hook = self.stub_names[x[0]]
            event += ":" + hook
            self.hooks.remove(hook)
            self.pending_sync = True
        elif name == "synchronize_srcu":
            assert not self.hooks and self.pending_sync
            self.srcu_done = True
        elif name == "synchronize_rcu":
            assert not self.hooks and self.pending_sync and self.srcu_done
            self.pending_sync = False
        elif name == "register_syscore_ops":
            assert len(self.hooks) == 6
            r.add("syscore")
        elif name == "unregister_syscore_ops":
            r.remove("syscore")
        elif name == "iounmap":
            assert not self.hooks and not self.pending_sync and x[0] == MEM + 0x9000
            r.remove("map")
        elif name == "sysfs_remove_group":
            assert "queue" in r and x[0] == self.group_ptr
            r.remove("sysfs")
        elif name == "destroy_workqueue":
            assert "sysfs" not in r and not self.hooks and not self.pending_sync
            assert x[0] == MEM + 0xb000
            r.remove("queue")
        elif name == "device_destroy":
            assert "queue" not in r and x[0] == self.class_ptr and x[1] == 0
            r.remove("device")
        elif name == "class_unregister":
            assert r <= {"class", "map"} and "class" in r and x[0] == self.class_ptr
            r.remove("class")
        else:
            raise AssertionError(f"Unexpected lifecycle service {name}")
        self.events.append(event)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def invoke(self, name):
        uc = self.uc
        uc.reg_write(arm.UC_ARM64_REG_X0, MEM + 0x5000)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
        uc.emu_start(self.fn[name], STOP, count=10000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        value = self.x(0) & 0xffffffff
        return value - (1 << 32) if value & 0x80000000 else value


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--candidate", required=True, type=Path)
    args = p.parse_args()
    m = Lifecycle(args.candidate)
    hooks = sorted(n for n in m.stubs if n.startswith("__tracepoint_android_vh_"))
    assert len(hooks) == 6
    cases = {}
    for fail in ["class", "device", "queue", "sysfs", "map", *hooks, None]:
        m.fail, m.events = fail, []
        m.srcu_done = False
        ret = m.invoke("msm_show_resume_probe")
        expected = -12 if fail in ("device", "queue") else -6 if fail == "map" else -5 if fail else 0
        assert ret == expected, (fail, ret, expected, m.events)
        if fail is None:
            assert m.resources == {"class", "device", "queue", "sysfs", "map", "syscore"}
            m.invoke("msm_show_resume_remove")
        assert not m.resources and not m.hooks and not m.pending_sync, (fail, m.events)
        cases[fail or "success_and_remove"] = m.events.copy()
    print(json.dumps({"scope": "Candidate-only ARM64 lifecycle with mocked resources",
                      "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                      "passed": len(cases), "cases": cases,
                      "limitations": ["No real sysfs, tracepoint concurrency or hardware execution"]}, indent=2))


if __name__ == "__main__":
    main()
