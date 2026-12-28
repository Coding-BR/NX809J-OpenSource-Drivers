#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the isolated ST21NFC ping routine with mocked I2C and GPIO."""
import argparse
import hashlib
import json
from itertools import product
from pathlib import Path

from test_soc_fan_emulation import Module, MEM, MASK, arm


class PingModule(Module):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name == "_printk":
            pass
        elif name == "gpiod_set_value":
            assert a == MEM + 0x5000
            self.events.append((name, b & 0xffffffff))
        elif name == "gpiod_get_value":
            assert a == MEM + 0x4000
            result = self.irqs[min(self.irq_index, len(self.irqs) - 1)]
            self.irq_index += 1
            self.events.append((name, result))
        elif name in ("msleep", "usleep_range_state"):
            self.events.append((name, a, b if name == "usleep_range_state" else 0,
                                c & 0xffffffff if name == "usleep_range_state" else 0))
        elif name == "i2c_transfer_buffer_flags":
            assert a == MEM + 0x3000 and d & 0xffff == 1
            offset = b - (MEM + 0x2100)
            count = c & 0xffffffff
            assert 0 <= offset < 260 and offset + count <= 260
            index = self.transfer_index
            self.transfer_index += 1
            if index == self.fail_at:
                result = -5 if self.fail_kind == "error" else max(0, count - 1)
                payload = b""
            else:
                if index == 0:
                    payload = bytes([0xaa])[:count]
                elif offset == 0 and count == 3:
                    payload = bytes(self.headers[min(self.header_index, len(self.headers) - 1)])
                    self.header_index += 1
                elif offset == 1 and count == 2:
                    payload = bytes([1, 2])
                elif offset == 2 and count == 1:
                    payload = bytes([2])
                else:
                    payload = bytes((0x30 + i) & 0xff for i in range(count))
                assert len(payload) == count
                self.put(b, payload)
                result = count
            self.events.append((name, offset, count, result, payload.hex()))
        else:
            raise AssertionError(f"Unexpected ping service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def scenario(self, case):
        opened, headers, irqs, self.fail_at, self.fail_kind = case
        self.headers, self.irqs = headers, irqs
        self.transfer_index = self.header_index = self.irq_index = 0
        self.events = []
        data = MEM + 0x2000
        self.put(data, bytes(0x400))
        self.u64(data + 0xa8, MEM + 0x3000)
        self.byte(data + 0x211, opened)
        self.u64(data + 0x3b0, MEM + 0x4000)
        self.u64(data + 0x3b8, MEM + 0x5000)
        ret = self.invoke("st21nfc_ping", data) & 0xffffffff
        return ret, bytes(self.uc.mem_read(data + 0x100, 260)).hex(), self.events


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    args = parser.parse_args()
    stock, candidate = PingModule(args.stock), PingModule(args.candidate)
    headers = (((0x60, 1, 2),), ((0x60, 0, 1),), ((0x7e, 0x60, 1),),
               ((0x7e, 0x7e, 0x60),), ((0x7e, 0x7e, 0x7e),),
               ((0x01, 2, 0),), ((0x60, 1, 2), (0x01, 0, 1)),
               ((0x60, 0, 1), (0x7e, 0x7e, 0x7e)), ((0x60, 0, 255),))
    irqs = ((0,), (1,), (1, 0), (1, 1, 0))
    cases, mismatch_count, differences = 0, 0, []
    for case in product((0, 1), headers, irqs, range(-1, 12), ("error", "short")):
        left, right = stock.scenario(case), candidate.scenario(case)
        cases += 1
        if left != right:
            mismatch_count += 1
            if len(differences) < 5:
                differences.append({"case": case, "stock": left, "candidate": right})
    print(json.dumps({"stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                      "cases": cases, "mismatch_count": mismatch_count, "differences": differences,
                      "limitations": ["Only the ping routine is compared",
                                      "I2C, GPIO and delays are mocked; no hardware is tested"]}, indent=2))
    if mismatch_count:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
