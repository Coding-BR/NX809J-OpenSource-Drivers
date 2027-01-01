#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare small sysfs callbacks with modeled formatting and user reads."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_gestures import Touch, DEVICE, STACK, STOP, arm

OUT = 0xb00000
MASK = (1 << 64) - 1


class Sysfs(Touch):
    functions = ("display_rotation_show", "tp_game_partition_read", "get_finger_lock_flag",
                 "tpd_test_cmd_show", "tp_BBAT_test_write", "tp_test_write")
    services = dict.fromkeys(("_printk", "snprintf", "simple_read_from_buffer",
                              "memset", "__stack_chk_fail"), 0)

    def __init__(self, path):
        super().__init__(path)
        self.uc.mem_map(OUT, 0x2000)

    def x(self, i):
        return self.uc.reg_read(arm.UC_ARM64_REG_X0 + i)

    def string(self, address):
        data = bytearray()
        for i in range(4096):
            c = self.uc.mem_read(address + i, 1)[0]
            if not c:
                return bytes(data)
            data.append(c)
        raise AssertionError("Unterminated modeled string")

    def service(self, uc, pc, size, context):
        name = self.stubs[pc]
        x, y, z, w, v = (self.x(i) for i in range(5))
        result = 0
        if name == "snprintf":
            fmt = self.string(z)
            if fmt == b"display rotation: %d\n":
                value = w & 0xffffffff
                value = value - (1 << 32) if value & (1 << 31) else value
                data = fmt % value
            elif fmt == b"%u\n":
                data = fmt % (w & 0xffffffff)
            elif fmt == b"%s\n":
                data = fmt % self.string(w)
            elif fmt == b"%d,%d,%d,%d":
                data = fmt % tuple(self.x(i) & 0xffffffff for i in range(3, 7))
            else:
                raise AssertionError(fmt)
            if y:
                uc.mem_write(x, data[:y-1] + b"\0")
            result = len(data)
        elif name == "simple_read_from_buffer":
            assert x == OUT and z == OUT + 0x1000
            pos = int.from_bytes(uc.mem_read(z, 8), "little", signed=True)
            data = bytes(uc.mem_read(w, v))
            self.events.append(("read", data.hex()))
            if pos < 0:
                result = -22
            elif pos < v and y:
                result = -14 if self.fail else min(y, v-pos)
                if result > 0:
                    uc.mem_write(x, data[pos:pos+result])
                    uc.mem_write(z, struct.pack("<Q", pos+result))
        elif name == "memset":
            if z:
                uc.mem_write(x, bytes([y & 255])*z)
            result = x
        elif name == "__stack_chk_fail":
            raise AssertionError("Stack check failed")
        elif name != "_printk":
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def run(self, name, value, count, offset, fail):
        uc = self.uc
        self.events, self.fail = [], fail
        uc.mem_write(DEVICE, bytes(8192))
        uc.mem_write(DEVICE+16, struct.pack("<I", value))
        uc.mem_write(DEVICE+1140, struct.pack("<I", value))
        label = ("game-" + str(value)).encode() + b"\0"
        uc.mem_write(DEVICE+65, label)
        uc.mem_write(OUT, bytes([0xa5])*0x1000)
        uc.mem_write(OUT+0x1000, struct.pack("<Q", offset & MASK))
        uc.mem_write(STACK+0x1000+1808, struct.pack("<Q", 0x123456789abcdef0))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK+0x1000)
        if name == "tpd_test_cmd_show":
            args = (DEVICE, OUT)
        elif name in ("tp_BBAT_test_write", "tp_test_write"):
            args = (0, OUT, count, OUT+0x1000)
        else:
            args = (0, OUT, count, OUT+0x1000)
        for i, arg in enumerate(args):
            uc.reg_write(arm.UC_ARM64_REG_X0+i, arg)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK+0x3ff0)
        uc.emu_start(self.fn[name][0], STOP, count=30000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (self.x(0), bytes(uc.mem_read(OUT, 4096)),
                bytes(uc.mem_read(OUT+0x1000, 8)), tuple(self.events))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    p.add_argument("--report-only", action="store_true")
    a = p.parse_args()
    old, new = (Sysfs(path) for path in (a.stock, a.candidate))
    counts, differences = {}, []
    for name in Sysfs.functions:
        if name == "tpd_test_cmd_show":
            cases = [(0, 0, 0, False)]
        elif name in ("tp_BBAT_test_write", "tp_test_write"):
            cases = [(0, count, 0, False) for count in (0, 1, 32, 4096)]
        else:
            cases = itertools.product((0, 1, 7, 0x7fffffff, 0x80000000, 0xffffffff),
                                      (0, 1, 8, 128, 4096), (0, 1, -1), (False, True))
        counts[name] = 0
        for case in cases:
            x, y = old.run(name, *case), new.run(name, *case)
            counts[name] += 1
            if x != y:
                differences.append(dict(function=name, case=case, stock_return=x[0],
                                        candidate_return=y[0], stock_events=x[3],
                                        candidate_events=y[3]))
    total = sum(counts.values())
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=total, passed=total-len(differences), match=not differences,
                          differences=len(differences), examples=differences[:4],
                          cases=counts, device_access=False,
                          scope="Six sysfs callbacks with modeled formatting and user reads."), indent=2))
    if differences and not a.report_only:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
