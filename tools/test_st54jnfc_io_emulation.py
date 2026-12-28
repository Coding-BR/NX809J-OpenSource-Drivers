#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare ST21NFC read and write paths with mocked I2C and user copies."""
import argparse
import hashlib
import json
from itertools import product
from pathlib import Path

from test_soc_fan_emulation import Module, MEM, MASK, arm


class IOModule(Module):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name in ("_printk", "mutex_lock", "mutex_unlock", "__check_object_size"):
            pass
        elif name == "gpiod_get_value":
            result = self.level
            self.events.append((name, result))
        elif name == "memset":
            self.put(a, bytes([b & 255]) * c)
            result = a
        elif name == "__arch_copy_to_user":
            self.events.append((name, c))
            result = min(c, 1) if self.copy_fail else 0
            self.put(a, bytes(uc.mem_read(b, c - result)))
        elif name == "memdup_user":
            self.events.append((name, c))
            if self.copy_fail:
                result = MASK - 13
            else:
                result = MEM + 0x9000
                self.put(result, bytes(uc.mem_read(a, b)))
        elif name == "i2c_transfer_buffer_flags":
            count, flags = c & 0xffffffff, d & 0xffff
            assert a == MEM + 0x3000
            self.events.append((name, count, flags))
            result = count if self.transfer_result is None else self.transfer_result
            if flags & 1 and result > 0:
                self.put(b, bytes((i + 23) & 255 for i in range(min(count, result))))
            elif not flags & 1:
                self.events.append(("sent", bytes(uc.mem_read(b, count)).hex()))
        elif name == "kfree":
            self.events.append((name,))
        elif name == "zlog_client_record":
            self.events.append((name, self.string(b).decode(), c & 0xffffffff))
        elif name == "zlog_client_notify":
            self.events.append((name, b & 0xffffffff))
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def scenario(self, case):
        operation, count, self.level, self.transfer_result, self.copy_fail, logging = case
        dev, client, file, user = (MEM + x for x in (0x2000, 0x3000, 0x4000, 0x7000))
        self.events = []
        self.put(dev, bytes(0x3d8))
        self.put(file, bytes(0x100))
        self.put(user, bytes((i * 7) & 255 for i in range(300)))
        self.u64(file + 0x20, dev + 0xb0)
        self.u64(dev + 0xa8, client)
        self.u64(dev + 0x3b0, MEM + 0x5000)
        self.u64(self.symbols["zlog_st21nfc_client"], MEM + 0x6100 if logging else 0)
        if operation == "read":
            ret = self.invoke("st21nfc_dev_read", file, user, count, 0)
        else:
            ret = self.invoke("st21nfc_dev_write", file, user, count, 0)
        return (ret & MASK, bytes(self.uc.mem_read(user, 300)).hex(),
                bytes(self.uc.mem_read(dev + 0x100, 260)).hex(), self.events)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = IOModule(args.stock), IOModule(args.candidate)
    cases, mismatches, differences = 0, 0, []
    for case in product(("read", "write"), (0, 1, 2, 259, 260, 261, 1024), (0, 1),
                        (None, -107, -6, -5, 0, 1, 259, 260, 261), (0, 1), (0, 1)):
        left, right = stock.scenario(case), candidate.scenario(case)
        cases += 1
        if left != right:
            mismatches += 1
            if len(differences) < 5:
                differences.append({"case": case, "stock_return": left[0],
                                    "candidate_return": right[0],
                                    "stock_events": left[3], "candidate_events": right[3]})
    print(json.dumps({"stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                      "cases": cases, "mismatch_count": mismatches, "differences": differences,
                      "limitations": ["I2C and user copies are mocked",
                                      "No hardware or kernel memory access tested"]}, indent=2))
    if mismatches:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
