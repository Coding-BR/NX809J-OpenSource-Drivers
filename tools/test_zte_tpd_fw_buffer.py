#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare firmware buffer lifecycle with modeled allocations and copies."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_gestures import Touch, DEVICE, INPUT, STACK, STOP, arm

FW, DATA, CACHE, TAGS = 0xb10000, 0xb20000, 0xc00000, 0xd00000
FUNCTIONS = ("tp_alloc_tp_firmware_data", "tp_free_tp_firmware_data",
             "tpd_copy_to_tp_firmware_data", "tpd_reset_fw_data_pos_and_size")


class FirmwareBuffer(Touch):
    functions = FUNCTIONS
    extra_sections = ((".codetag.alloc_tags", TAGS),)
    external_data = {"kmalloc_caches": CACHE}
    services = dict.fromkeys(("__kmalloc_cache_noprof", "kmalloc_noprof", "vmalloc_noprof",
                              "vfree", "kfree", "memset", "memcpy", "strlen", "_printk",
                              "__fortify_panic", "__stack_chk_fail"), 0)

    def __init__(self, path):
        super().__init__(path)
        for address, size in ((FW, 4096), (DATA, 4096), (CACHE, 4096), (INPUT, 4096)):
            self.uc.mem_map(address, size)
        self.uc.mem_write(CACHE + 0x28, struct.pack("<Q", CACHE + 0x100))

    def x(self, i):
        return self.uc.reg_read(arm.UC_ARM64_REG_X0 + i)

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        a, b, c = (self.x(i) for i in range(3))
        result = 0
        if name in ("__kmalloc_cache_noprof", "kmalloc_noprof"):
            if name == "__kmalloc_cache_noprof":
                assert a == CACHE + 0x100 and c == 24
                flags = b
            else:
                assert a == 24
                flags = b
            self.events.append(("alloc_struct", flags))
            result = 0 if self.failure == 1 else FW
            if result:
                uc.mem_write(FW, bytes(24) if flags & 0x100 else bytes([0xa5]) * 24)
        elif name == "vmalloc_noprof":
            self.events.append(("alloc_data", a))
            result = 0 if self.failure == 2 else DATA
            if result:
                assert a <= 4096
                uc.mem_write(DATA, bytes([0xa5]) * a)
        elif name in ("vfree", "kfree"):
            assert a == (DATA if name == "vfree" else FW)
            self.events.append((name, a, bytes(uc.mem_read(FW, 16))))
        elif name == "memset":
            assert a == DATA and c <= 4096
            uc.mem_write(a, bytes([b & 255]) * c)
            self.events.append((name, a, b & 255, c))
            result = a
        elif name == "memcpy":
            assert DATA <= a <= DATA + 4096 and b == INPUT and c <= 4096
            if c:
                uc.mem_write(a, bytes(uc.mem_read(b, c)))
            self.events.append((name, a, b, c))
            result = a
        elif name == "strlen":
            assert a == INPUT
            result = len(bytes(uc.mem_read(a, 64)).split(b"\0", 1)[0])
            self.events.append((name, result))
        elif name != "_printk":
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result)

    def run(self, operation, state, position, size, payload, failure):
        uc = self.uc
        self.events, self.failure = [], failure
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(FW, struct.pack("<QQQ", size, DATA if state == 2 else 0, 0xa5a5a5a5))
        uc.mem_write(DATA, bytes([0xa5]) * 128)
        uc.mem_write(INPUT, payload + bytes(64 - len(payload)))
        uc.mem_write(DEVICE + 0xc58, struct.pack("<Q", FW if state else 0))
        uc.mem_write(DEVICE + 0x448, struct.pack("<I", position))
        uc.mem_write(STACK + 0x1000 + 1808, struct.pack("<Q", 0x123456789abcdef0))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK + 0x1000)
        arg = size if operation == FUNCTIONS[0] else INPUT if operation == FUNCTIONS[2] else 0
        for reg, value in ((arm.UC_ARM64_REG_X0, arg), (arm.UC_ARM64_REG_X30, STOP),
                           (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn[operation][0], STOP, count=6000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        result = self.x(0) & 0xffffffff if operation in (FUNCTIONS[0], FUNCTIONS[2]) else None
        return (result, tuple(self.events), bytes(uc.mem_read(DEVICE, 0x2000)),
                bytes(uc.mem_read(FW, 24)), bytes(uc.mem_read(DATA, 128)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    old, new = (FirmwareBuffer(path) for path in (a.stock, a.candidate))
    count = corrected = 0
    cases = []
    for state, size, failure in itertools.product(range(3), (1, 8, 64), range(3)):
        cases.append((FUNCTIONS[0], state, 3, size, b"", failure))
    for state, position in itertools.product(range(3), (0, 3, 8)):
        cases.append((FUNCTIONS[1], state, position, 8, b"", 0))
        if state:
            cases.append((FUNCTIONS[3], state, position, 8, b"", 0))
    for state, position, size, payload in itertools.product(
            range(3), (0, 3, 8), (0, 1, 8), (b"", b"abc", b"abcdefghi")):
        cases.append((FUNCTIONS[2], state, position, size, payload, 0))
    for case in cases:
        x, y = old.run(*case), new.run(*case)
        operation, _, _, _, _, failure = case
        if operation == FUNCTIONS[0] and failure == 2:
            # The candidate clears the device pointer after freeing the failed allocation.
            assert x[0] == y[0] == 0xfffffff4 and x[1] == y[1] and x[3:] == y[3:]
            assert int.from_bytes(x[2][0xc58:0xc60], "little") == FW
            assert int.from_bytes(y[2][0xc58:0xc60], "little") == 0
            adjusted = bytearray(x[2])
            adjusted[0xc58:0xc60] = bytes(8)
            assert bytes(adjusted) == y[2]
            corrected += 1
        elif x != y:
            raise AssertionError((case, x[:2], y[:2], [u == v for u, v in zip(x[2:], y[2:])]))
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          corrected_failure_states=corrected,
                          scope="Firmware lifecycle with modeled allocation and copies. Allocation failure clears the freed pointer in the candidate."), indent=2))


if __name__ == "__main__":
    main()
