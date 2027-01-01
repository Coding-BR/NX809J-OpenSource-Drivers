#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare sysfs log commands with modeled user copies and integer parsing."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import re
import struct

from elftools.elf.elffile import ELFFile
from test_zte_tpd_gestures import Touch, STACK, STUB, STOP, arm

USER = 0xb00000
OUTPUT = USER + 0x1000
MASK = (1 << 64) - 1


class DebugWrite(Touch):
    functions = ("tp_zlog_debug_write",)
    services = dict.fromkeys(("_printk", "__check_object_size", "_inline_copy_from_user",
                              "kstrtouint", "tpd_zlog_record_notify", "__stack_chk_fail"), 0)

    def __init__(self, path):
        super().__init__(path)
        self.uc.mem_map(USER, 0x1000)
        with path.open("rb") as f:
            elf = ELFFile(f)
            syms = elf.get_section_by_name(".symtab")
            targets = {}
            for sym in syms.get_symbol_by_name("_inline_copy_from_user") or []:
                if isinstance(sym["st_shndx"], int):
                    targets[0x100000+sym["st_value"]] = True
            start, size = self.fn["tp_zlog_debug_write"]
            for pc in range(start, start+size, 4):
                word, = struct.unpack("<I", self.uc.mem_read(pc, 4))
                if word & 0xfc000000 != 0x94000000:
                    continue
                delta = word & 0x03ffffff
                if delta & 0x02000000:
                    delta -= 0x04000000
                if pc+4*delta in targets:
                    stub = STUB+0xb00
                    self.stubs[stub] = "_inline_copy_from_user"
                    self.uc.mem_write(stub, struct.pack("<I", 0xd65f03c0))
                    self.uc.mem_write(pc, struct.pack("<I", 0x94000000 | (((stub-pc) >> 2) & 0x03ffffff)))

    def x(self, i):
        return self.uc.reg_read(arm.UC_ARM64_REG_X0+i)

    def string(self, addr):
        data = bytearray()
        for i in range(32):
            c = self.uc.mem_read(addr+i, 1)[0]
            if not c:
                return bytes(data)
            data.append(c)
        raise AssertionError("Unterminated input")

    @staticmethod
    def number(data, base):
        assert base == 0
        if not re.fullmatch(rb"\+?(?:0[xX][0-9a-fA-F]+|0[0-7]*|[1-9][0-9]*)\n?", data):
            return None
        data = data.removesuffix(b"\n").removeprefix(b"+")
        radix = 16 if data.lower().startswith(b"0x") else 8 if data.startswith(b"0") else 10
        value = int(data, radix)
        return value if value <= 0xffffffff else None

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z = (self.x(i) for i in range(3))
        result = 0
        if name == "_inline_copy_from_user":
            assert y == USER and z == min(len(self.data), 9)
            if self.fail:
                result = z or 1
            elif z:
                uc.mem_write(x, bytes(uc.mem_read(y, z)))
        elif name == "kstrtouint":
            value = self.number(self.string(x), y)
            if value is None:
                result = -22
            else:
                uc.mem_write(z, struct.pack("<I", value))
        elif name == "tpd_zlog_record_notify":
            self.events.append(x & 0xffffffff)
        elif name == "__stack_chk_fail":
            raise AssertionError("Stack check failed")
        elif name not in ("_printk", "__check_object_size"):
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def run(self, data, fail):
        uc = self.uc
        self.data, self.fail, self.events = data, fail, []
        uc.mem_write(USER, data+b"\0")
        uc.mem_write(STACK+0x1000+1808, struct.pack("<Q", 0x123456789abcdef0))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK+0x1000)
        for reg, value in ((arm.UC_ARM64_REG_X0, 0), (arm.UC_ARM64_REG_X1, USER),
                           (arm.UC_ARM64_REG_X2, len(data)), (arm.UC_ARM64_REG_X3, 0),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK+0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn["tp_zlog_debug_write"][0], STOP, count=10000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return self.x(0), tuple(self.events)


class DebugRead(Touch):
    functions = ("tp_zlog_debug_read",)
    services = dict.fromkeys(("snprintf", "simple_read_from_buffer", "__stack_chk_fail"), 0)

    def __init__(self, path):
        super().__init__(path)
        self.uc.mem_map(USER, 0x2000)

    def x(self, i):
        return self.uc.reg_read(arm.UC_ARM64_REG_X0+i)

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z, w, n = (self.x(i) for i in range(5))
        result = 0
        if name == "snprintf":
            fmt = bytearray()
            for i in range(32):
                ch = uc.mem_read(z+i, 1)[0]
                if not ch:
                    break
                fmt.append(ch)
            assert bytes(fmt) == b"this no use" and y == 50
            uc.mem_write(x, bytes(fmt)+b"\0")
            result = len(fmt)
        elif name == "simple_read_from_buffer":
            assert x == USER and z == OUTPUT
            pos = int.from_bytes(uc.mem_read(z, 8), "little", signed=True)
            data = bytes(uc.mem_read(w, n))
            self.events.append(data)
            if pos < 0:
                result = -22
            elif pos < n and y:
                result = -14 if self.fail else min(y, n-pos)
                if result > 0:
                    uc.mem_write(x, data[pos:pos+result])
                    uc.mem_write(z, struct.pack("<Q", pos+result))
        else:
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def run(self, count, offset, fail):
        uc = self.uc
        self.events, self.fail = [], fail
        uc.mem_write(USER, bytes([0xa5])*0x1000)
        uc.mem_write(OUTPUT, struct.pack("<Q", offset & MASK))
        uc.mem_write(STACK+0x1000+1808, struct.pack("<Q", 0x123456789abcdef0))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK+0x1000)
        for reg, value in ((arm.UC_ARM64_REG_X0, 0), (arm.UC_ARM64_REG_X1, USER),
                           (arm.UC_ARM64_REG_X2, count), (arm.UC_ARM64_REG_X3, OUTPUT),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK+0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn["tp_zlog_debug_read"][0], STOP, count=10000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (self.x(0), tuple(self.events), bytes(uc.mem_read(USER, 32)),
                bytes(uc.mem_read(OUTPUT, 8)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    p.add_argument("--report-only", action="store_true")
    a = p.parse_args()
    old, new = (DebugWrite(path) for path in (a.stock, a.candidate))
    inputs = [str(i).encode() for i in range(21)]
    inputs += [b"0x1", b"0xf\n", b"01", b"017", b"+3\n", b"08", b"", b"x",
               b"1\n", b" 1", b"1234567890", b"4294967295"]
    total, failed, examples, notified = 0, 0, [], 0
    for data, fail in itertools.product(inputs, (False, True)):
        x, y = old.run(data, fail), new.run(data, fail)
        total += 1
        notified += bool(x[1])
        if x != y:
            failed += 1
            if len(examples) < 4:
                examples.append(dict(input_hex=data.hex(), copy_failure=fail, stock=x, candidate=y))
    write_count = total
    old_read, new_read = (DebugRead(path) for path in (a.stock, a.candidate))
    for case in itertools.product((0, 1, 8, 32, 4096), (0, 1, -1), (False, True)):
        x, y = old_read.run(*case), new_read.run(*case)
        total += 1
        if x != y:
            failed += 1
            if len(examples) < 4:
                examples.append(dict(read_case=case, stock_return=x[0], candidate_return=y[0]))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=total, passed=total-failed, match=not failed,
                          differences=failed, notification_cases=notified, examples=examples,
                          write_cases=write_count, read_cases=total-write_count,
                          device_access=False, scope="Sysfs log reads and writes with modeled services."), indent=2))
    if failed and not a.report_only:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
