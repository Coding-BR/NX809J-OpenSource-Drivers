#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Exercise FastRPC signal-wait tracepoints with ARM64 jump labels enabled."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from test_fastrpc_signal_arm64 import SignalModule, verify_layout
from test_soc_fan_emulation import MEM, MASK, arm

CPU_MASK = MEM + 0x12000
TASK = MEM + 0x13000
PROBES = MEM + 0x14000
CALLBACKS = (MEM + 0x15000, MEM + 0x16000)
DATA = (MEM + 0x17000, MEM + 0x17100)
KCFI_TYPE = 0x2f14c36e


def trace_jumps(path):
    with path.open("rb") as f:
        elf = ELFFile(f)
        table = elf.get_section_by_name(".symtab")
        wait, = table.get_symbol_by_name("fastrpc_dspsignal_wait")
        section, start, size = wait["st_shndx"], wait["st_value"], wait["st_size"]
        rel = elf.get_section_by_name(".rela__jump_table")
        entries = {r["r_offset"]: r for r in rel.iter_relocations()}
        jumps = []
        for pos in sorted(entries):
            r = entries[pos]
            if r["r_info_type"] != 261 or pos + 4 not in entries or pos + 8 not in entries:
                continue
            sym = table.get_symbol(r["r_info_sym"])
            offset = sym["st_value"] + r["r_addend"]
            if sym["st_shndx"] != section or not start <= offset < start + size:
                continue
            target, key = entries[pos + 4], entries[pos + 8]
            if target["r_info_type"] != 261 or key["r_info_type"] != 260:
                raise ValueError("Unexpected jump-label relocation")
            ts = table.get_symbol(target["r_info_sym"])
            ks = table.get_symbol(key["r_info_sym"])
            if ts["st_shndx"] != section or ks.name != "__tracepoint_fastrpc_dspsignal" or key["r_addend"] != 8:
                raise ValueError("Unexpected tracepoint target")
            jumps.append((offset - start, ts["st_value"] + target["r_addend"] - start))
        if len(jumps) != 2:
            raise ValueError(("Unexpected tracepoint count", jumps))
        return jumps


class TraceModule(SignalModule):
    external_data = {"__cpu_online_mask": CPU_MASK}

    def __init__(self, path):
        super().__init__(path, large_sections=True)
        self.uc.mem_map(MEM + 0x10000, 0x10000)
        self.jumps = trace_jumps(path)
        self.entry = self.symbols["fastrpc_dspsignal_wait"]
        self.enabled = False
        for callback in CALLBACKS:
            self.u32(callback - 4, KCFI_TYPE)
            self.u32(callback, 0xd65f03c0)  # ret
            self.uc.hook_add(UC_HOOK_CODE, self.probe, begin=callback, end=callback)

    def probe(self, uc, pc, size, ctx):
        i = CALLBACKS.index(pc)
        data, label, signal, state, timeout = (self.x(j) for j in range(5))
        assert data == DATA[i]
        self.trace_calls.append((i, self.string(label), signal & 0xffffffff,
                                 state & 0xffffffff, timeout & 0xffffffff))

    def scenario(self, signal_id, state, group, wait_result, wake, timeout,
                 enabled, online, probes):
        self.trace_calls = []
        self.u64(CPU_MASK, int(online))
        self.put(TASK, bytes(0x1000))
        # The high word suppresses rescheduling in the modeled preemption counter.
        self.u64(TASK + 0x10, 1 << 32)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, TASK)
        self.put(PROBES, bytes(0x100))
        for i in range(probes):
            self.u64(PROBES + i * 0x18, CALLBACKS[i])
            self.u64(PROBES + i * 0x18 + 8, DATA[i])
        self.u64(self.symbols["__tracepoint_fastrpc_dspsignal"] + 0x48, PROBES if probes else 0)
        if enabled != self.enabled:
            for offset, target in self.jumps:
                addr = self.entry + offset
                delta = target - offset
                assert delta % 4 == 0 and -(1 << 27) <= delta < (1 << 27)
                opcode = 0x14000000 | ((delta >> 2) & 0x3ffffff) if enabled else 0xd503201f
                self.u32(addr, opcode)
                self.uc.ctl_remove_cache(addr, addr + 4)
            self.enabled = enabled
        result = super().scenario(signal_id, state, group, wait_result, wake, timeout)
        assert self.read(TASK + 0x10, 8) == 1 << 32
        return result, self.trace_calls


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "layout"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    verify_layout(a.layout)
    stock, candidate = (TraceModule(path) for path in (a.stock, a.candidate))
    cases = 0
    for case in itertools.product((0, 255, 256, 1023, 1024), range(5), (False, True),
                                  (-4, 0, 1), (0, 2, 3), (0, 100, 0xffffffff),
                                  (False, True), (False, True), (0, 1, 2)):
        old, new = stock.scenario(*case), candidate.scenario(*case)
        if old != new:
            raise AssertionError((case, old, new))
        signal, state, group, result, wake, timeout, enabled, online, probes = case
        traces = old[1]
        count = 2 * probes if (enabled and online and probes and
                  signal < 1024 and group and state == 1) else 0
        assert len(traces) == count, (case, traces, count)
        if traces:
            assert traces[0][1:4] == (b"wait", signal, 1)
            assert traces[-1][1:4] == (b"wakeup", signal, wake if result > 0 else 1)
        cases += 1
    print(json.dumps({"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                      "cases": cases, "differences": 0,
                      "limitations": ["Jump labels are patched only in emulator memory.",
                                      "Trace callbacks, CPU mask, task state, locks and waits are modeled.",
                                      "Real concurrent tracing, interrupts and hardware remain untested."]},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
