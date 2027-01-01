#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare FastRPC signal waits in ARM64 emulation with mocked kernel services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile
from test_soc_fan_emulation import Module, MEM, MASK, arm

LAYOUT = {
    "nx_layout_user_cctx": 0x80,
    "nx_layout_user_lock": 0x144,
    "nx_layout_user_groups": 0x1f8,
    "nx_layout_channel_dev": 0xa8,
    "nx_layout_signal_comp": 0,
    "nx_layout_signal_state": 0x20,
    "nx_layout_signal_size": 0x28,
    "nx_layout_request_id": 4,
    "nx_layout_request_timeout": 8,
}


def verify_layout(path):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        if elf["e_machine"] != "EM_AARCH64":
            raise ValueError("Expected AArch64 layout object")
        table = elf.get_section_by_name(".symtab")
        actual = {}
        for name in LAYOUT:
            sym, = table.get_symbol_by_name(name)
            data = elf.get_section(sym["st_shndx"]).data()
            start = sym["st_value"]
            actual[name] = int.from_bytes(data[start:start + 8], "little")
        if actual != LAYOUT:
            raise ValueError("Unexpected candidate layout: " + str(actual))
        return actual


class SignalModule(Module):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b = self.x(0), self.x(1)
        result = 0
        if name == "__usecs_to_jiffies":
            # Both modules receive the same modeled conversion.
            result = a & 0xffffffff
        elif name == "_raw_spin_lock_irqsave":
            assert not self.locked and a == MEM + 0x1144
            self.locked = True
            result = 0x1234
        elif name == "_raw_spin_unlock_irqrestore":
            assert self.locked and b == 0x1234
            self.locked = False
        elif name in ("wait_for_completion_interruptible", "wait_for_completion_interruptible_timeout"):
            assert not self.locked and a == self.sig
            self.calls.append((name, b if name.endswith("_timeout") else 0))
            result = self.wait_result
            if result > 0:
                self.u32(self.sig, 0)
                self.u32(self.sig + 32, self.wake)
        elif name == "_dev_err":
            self.calls.append((name, self.string(b)))
        else:
            raise AssertionError("Unexpected kernel service " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def scenario(self, signal_id, state, group, wait_result, wake, timeout):
        self.locked, self.calls = False, []
        self.wait_result, self.wake = wait_result, wake
        user, request, base, channel = (MEM + n for n in (0x1000, 0x3000, 0x4000, 0x8000))
        self.put(user, bytes(0x9000))
        self.u64(user + 0x80, channel)
        self.u64(channel + 0xa8, MEM + 0xf000)
        self.u32(request + 4, signal_id)
        self.u32(request + 8, timeout)
        self.sig = base + (signal_id % 256) * 40
        if group and signal_id < 1024:
            self.u64(user + 0x1f8 + (signal_id // 256) * 8, base)
        self.u32(self.sig, 7)
        self.u32(self.sig + 32, state)
        result = self.invoke("fastrpc_dspsignal_wait", user, request) & 0xffffffff
        assert not self.locked
        return result, self.read(self.sig, 4), self.read(self.sig + 32, 4), self.calls


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "layout"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    layout = verify_layout(a.layout)
    stock, candidate = (SignalModule(path, large_sections=True) for path in (a.stock, a.candidate))
    cases = 0
    states = (0, 1, 2, 3, 4, 0x7fffffff, 0x80000000, 0xffffffff)
    for case in itertools.product((0, 1, 255, 256, 1023, 1024, 0xffffffff), states,
                                  (False, True), (-512, -4, 0, 1, 2), states,
                                  (0, 1, 100, 0x7fffffff, 0xffffffff)):
        old, new = stock.scenario(*case), candidate.scenario(*case)
        if old != new:
            raise AssertionError((case, old, new))
        cases += 1
    print(json.dumps({
        "stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
        "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
        "cases": cases, "differences": 0, "layout": layout,
        "limitations": ["Locks, waits, logging and time conversion are mocked.",
                        "Tracepoint activity, concurrent races and DSP hardware remain untested."],
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
