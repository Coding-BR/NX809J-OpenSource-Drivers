#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare FastRPC transmit completion and history with modeled kernel services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_fastrpc_send_arm64 import SendModule, load_layout, CHANNEL
from test_soc_fan_emulation import MEM, STOP, MASK, arm

CLOCK_NS = 1234567890
FLAGS = 0x1234


class LoggedModule(SendModule):
    def __init__(self, path):
        super().__init__(path, large_sections=True)
        self.uc.mem_map(MEM + 0x10000, 0x20000)

    def finish_service(self, uc, result):
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def transport(self, uc, pc, size, ctx):
        assert self.x(0) == CHANNEL and self.x(2) == self.layout["msg_size"]
        self.message = bytes(uc.mem_read(self.x(1), self.x(2)))
        self.events.append("send")
        self.finish_service(uc, self.send_result)

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        if name == "_dev_err":
            self.events.append("error")
            return super().service(uc, pc, size, ctx)
        if name == "ktime_get_with_offset":
            assert self.x(0) == 1
            self.events.append("clock")
            self.finish_service(uc, CLOCK_NS)
        elif name == "ns_to_timespec64":
            assert self.x(0) == CLOCK_NS
            self.events.append("timespec")
            self.finish_service(uc, CLOCK_NS // 1000000000)
            uc.reg_write(arm.UC_ARM64_REG_X1, CLOCK_NS % 1000000000)
        elif name == "_raw_spin_lock_irqsave":
            assert not self.locked and self.x(0) == CHANNEL + self.layout["channel_tx_lock"]
            self.locked = True
            self.events.append("lock")
            self.finish_service(uc, FLAGS)
        elif name == "_raw_spin_unlock_irqrestore":
            assert self.locked and self.x(0) == CHANNEL + self.layout["channel_tx_lock"]
            assert self.x(1) == FLAGS
            self.locked = False
            self.events.append("unlock")
            self.finish_service(uc, 0)
        else:
            raise AssertionError("Unexpected kernel service " + name)

    def logged_scenario(self, case, send_result, index):
        l = self.layout
        self.events, self.locked, self.send_result = [], False, send_result
        self.u32(CHANNEL + l["channel_tx_index"], index)
        start = CHANNEL + l["channel_tx_msgs"] + index * l["tx_size"]
        self.put(start, bytes([0xa5]) * l["tx_size"])
        super().scenario(*case)
        assert self.uc.reg_read(arm.UC_ARM64_REG_PC) == STOP and not self.locked
        result = self.x(0) & 0xffffffff
        next_index = self.read(CHANNEL + l["channel_tx_index"], 4)
        if self.message is None:
            assert result == (-14 & 0xffffffff) and self.events == ["error"]
            assert next_index == index
            return result, next_index, tuple(self.events), None
        assert result == (send_result & 0xffffffff)
        assert self.events == ["send", "clock", "timespec", "lock", "unlock"]
        assert next_index == (index + 1) % l["tx_count"]
        assert bytes(self.uc.mem_read(start + l["tx_msg"], l["msg_size"])) == self.message
        assert self.read(start + l["tx_error"], 4) == (send_result & 0xffffffff)
        assert self.read(start + l["tx_ns"], 8) == CLOCK_NS
        return result, next_index, tuple(self.events), bytes(self.uc.mem_read(start, l["tx_size"]))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "layout"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    layout = load_layout(a.layout)
    assert layout["tx_count"] == 128 and layout["tx_size"] == 56
    modules = [LoggedModule(path) for path in (a.stock, a.candidate)]
    for m in modules:
        m.layout = layout
    count = 0
    for tid, prio, kernel, pd, buf, result, index in itertools.product(
        (12345, 0x4000000), (0, 1, 63), (0, layout["zero_pid"]),
        (layout["root_pd"], layout["sensors_pd"], 0xffffffff), (False, True),
        (0, -5, -19), (0, 126, 127)
    ):
        case = (tid, prio, kernel, pd, 4097, buf)
        old, new = (m.logged_scenario(case, result, index) for m in modules)
        assert old == new, (case, result, index, old, new)
        count += 1
    print(json.dumps({
        "stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
        "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
        "layout_sha256": hashlib.sha256(a.layout.read_bytes()).hexdigest(),
        "cases": count, "differences": 0,
        "scope": "ARM64 send return and TX history, with modeled transport, clock and locks. Tracepoints disabled; no DSP or hardware."
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
