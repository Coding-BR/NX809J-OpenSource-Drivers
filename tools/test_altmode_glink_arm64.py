#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare selected Altmode GLINK paths in ARM64 emulation."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_soc_fan_emulation import Module, MEM, MASK, arm


class AltmodeModule(Module):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name == "_printk":
            self.events.append((name, self.string(a)))
        elif name == "ipc_log_string":
            self.events.append((name, self.string(b)))
        elif name == "memcpy":
            self.put(a, bytes(uc.mem_read(b, c)) if c else b"")
            result = a
        elif name == "pmic_glink_write":
            self.events.append((name, bytes(uc.mem_read(b, c))))
            result = self.write_result
        elif name == "wait_for_completion_timeout":
            self.events.append((name, b))
            result = self.wait_result
        elif name == "idr_find":
            self.events.append((name, b & 0xffffffff))
            result = MEM + 0x4000 if self.client_found else 0
        elif name in ("mutex_lock", "mutex_unlock", "complete", "cancel_work_sync"):
            self.events.append((name,))
        elif name == "queue_work_on":
            self.events.append((name, a & 0xffffffff, d & 0xffffffff))
            result = 1
        elif name == "queue_delayed_work_on":
            self.events.append((name, a & 0xffffffff, d))
            result = 1
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def reset(self):
        self.put(MEM + 0x1000, bytes(0x6000))
        self.events = []
        self.write_result = 0
        self.wait_result = 1
        self.client_found = False
        self.u64(self.externals["system_wq"], MEM + 0x7000)

    def send(self, length, write_result, wait_result):
        self.reset()
        self.write_result, self.wait_result = write_result, wait_result
        payload = bytes(range(32))
        self.put(MEM + 0x3000, payload)
        result = self.invoke("__altmode_send_data", MEM + 0x1000, MEM + 0x3000, length)
        return result & 0xffffffff, self.events[:]

    def callback(self, opcode, length, svid, port, found):
        self.reset()
        self.client_found = found
        self.put(MEM + 0x3000, struct.pack("<III", 32780, 1, (svid << 16) | opcode)
                 + bytes([port]) + bytes(range(1, 16)) + bytes(4))
        result = self.invoke("altmode_callback", MEM + 0x1000, MEM + 0x3000, length)
        return (result & 0xffffffff, self.events[:],
                bytes(self.uc.mem_read(MEM + 0x4060, 16)), self.read(MEM + 0x1178, 1))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    stock, candidate = AltmodeModule(args.stock), AltmodeModule(args.candidate)
    sends = callbacks = 0
    for length, write, wait in itertools.product((*range(13), 32, MASK), (0, -5, -22), (0, 1, 250)):
        a, b = stock.send(length, write, wait), candidate.send(length, write, wait)
        assert a == b, ("send", length, write, wait, a, b)
        expected = -22 if length > 8 else write if write else 0 if wait else -110
        assert a[0] == expected & 0xffffffff
        if length <= 8:
            wire = next(event[1] for event in a[1] if event[0] == "pmic_glink_write")
            assert len(wire) == 24
            assert struct.unpack_from("<III", wire) == (32780, 1, 0x15)
            assert wire[12:12 + length] == bytes(range(length))
            assert wire[12 + length:] == bytes(12 - length)
        sends += 1
    for op, length, svid, port, found in itertools.product(
            (0, 0x15, 0x16, 0xff), range(41), (0, 0xff01, 0xffff), (0, 3, 255), (False, True)):
        a = stock.callback(op, length, svid, port, found)
        b = candidate.callback(op, length, svid, port, found)
        assert a == b, ("callback", op, length, svid, port, found, a, b)
        assert a[0] == (-22 if op == 0x16 and length != 32 else 0) & 0xffffffff
        callbacks += 1
    print(json.dumps({
        "scope": "ARM64 send and receive callback with mocked GLINK and workqueues",
        "stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
        "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
        "send_cases": sends, "callback_cases": callbacks, "mismatches": 0,
        "limitations": ["GLINK, completion, IDR and workqueues are mocked",
                        "Log format strings are compared, not formatted arguments",
                        "No real firmware, concurrency or kernel integration"]
    }, indent=2))


if __name__ == "__main__":
    main()
