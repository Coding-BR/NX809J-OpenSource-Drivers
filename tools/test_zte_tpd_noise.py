#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare noise reads and cleanup with modeled locks, callbacks and frees."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_gestures import Touch, DEVICE, STACK, STUB, STOP, arm

OUTPUT, FW, DATA = 0xb00000, 0xb10000, 0xb20000
CALLBACK = STUB + 0x800
TAG = 0x73fc0d79


class Noise(Touch):
    functions = ("get_tp_noise_show", "get_tp_noise_store")
    services = dict.fromkeys(("mutex_lock", "mutex_unlock", "snprintf", "_printk",
                              "simple_read_from_buffer", "vfree", "kfree", "__stack_chk_fail"), 0)

    def __init__(self, path):
        super().__init__(path)
        for address in (OUTPUT, FW, DATA):
            self.uc.mem_map(address, 4096)
        self.uc.mem_write(CALLBACK - 4, struct.pack("<II", TAG, 0xd65f03c0))

    def x(self, n):
        return self.uc.reg_read(arm.UC_ARM64_REG_X0 + n)

    def service(self, uc, pc, size, ctx):
        if pc == CALLBACK:
            assert self.x(0) == DEVICE
            self.events.append(("callback",))
            if self.has_fw:
                uc.mem_write(FW, struct.pack("<Q", self.updated))
            result = 0
        else:
            name = self.stubs[pc]
            result = 0
            if name in ("mutex_lock", "mutex_unlock"):
                assert self.x(0) == DEVICE + 0xc60
                self.events.append((name,))
            elif name in ("vfree", "kfree"):
                address = self.x(0)
                assert address == (DATA if name == "vfree" else FW)
                self.events.append((name, address, bytes(uc.mem_read(FW + 8, 8))))
            elif name == "snprintf":
                dest, limit, fmt, value = (self.x(i) for i in range(4))
                assert limit == 30 and bytes(uc.mem_read(fmt, 5)) == b"%zu\n\0"
                text = f"{value}\n".encode()
                uc.mem_write(dest, text[:limit-1] + b"\0")
                result = len(text)
                self.events.append((name, text))
            elif name == "simple_read_from_buffer":
                dest, count, pos, source, length = (self.x(i) for i in range(5))
                assert dest == OUTPUT and int.from_bytes(uc.mem_read(pos, 8), "little") == 0
                result = min(count, length)
                if result:
                    uc.mem_write(dest, bytes(uc.mem_read(source, result)))
                uc.mem_write(pos, struct.pack("<Q", result))
                self.events.append((name, count, length))
            elif name != "_printk":
                raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result)

    def run(self, name, fw_state, size, callback, count, offset):
        uc = self.uc
        self.events, self.has_fw, self.updated = [], bool(fw_state), size ^ 1
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(FW, bytes(0x18))
        uc.mem_write(FW, struct.pack("<QQ", size, DATA if fw_state == 2 else 0))
        uc.mem_write(DEVICE + 0xc58, struct.pack("<Q", FW if fw_state else 0))
        uc.mem_write(DEVICE + 0xee8, struct.pack("<Q", CALLBACK if callback else 0))
        uc.mem_write(DEVICE + 0x448, struct.pack("<I", 123))
        uc.mem_write(OUTPUT, bytes([0xa5]) * 64)
        uc.mem_write(OUTPUT + 0x100, struct.pack("<Q", offset))
        uc.mem_write(STACK + 0x1000 + 1808, struct.pack("<Q", 0x123456789abcdef0))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK + 0x1000)
        for reg, value in ((arm.UC_ARM64_REG_X0, 0), (arm.UC_ARM64_REG_X1, OUTPUT),
                           (arm.UC_ARM64_REG_X2, count), (arm.UC_ARM64_REG_X3, OUTPUT + 0x100),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn[name][0], STOP, count=5000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (self.x(0), tuple(self.events), bytes(uc.mem_read(DEVICE, 0x2000)),
                bytes(uc.mem_read(FW, 0x18)), bytes(uc.mem_read(OUTPUT, 0x108)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    old, new = (Noise(path) for path in (args.stock, args.candidate))
    cases = 0
    for case in itertools.product(Noise.functions, (0, 1, 2), (0, 1, 123, 2**64-1),
                                  (False, True), (0, 1, 30), (0, 1)):
        a, b = old.run(*case), new.run(*case)
        if a != b:
            raise AssertionError((case, a[:2], b[:2], [x == y for x, y in zip(a[2:], b[2:])]))
        name, state, size, callback, count, offset = case
        if name.endswith("store"):
            assert a[0] == count
            assert [event[0] for event in a[1]] == (["mutex_lock"] +
                    (["vfree"] if state == 2 else []) + (["kfree"] if state else []) + ["mutex_unlock"])
        elif offset:
            assert a[:2] == (0, ())
        else:
            assert a[1][0] == ("mutex_lock",) and ("callback",) in a[1] if callback else a[1][0] == ("mutex_lock",)
            assert a[0] == min(count, len(f"{size ^ int(callback)}\n".encode())) if state else a[0] == 0
        cases += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          case_count=cases, passed=cases, match=True, device_access=False,
                          scope="Noise read and cleanup with modeled callbacks, locks, copies and frees."), indent=2))


if __name__ == "__main__":
    main()
