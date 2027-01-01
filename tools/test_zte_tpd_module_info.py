#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare module information formatting, callbacks and read offsets offline."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import re
import struct

from test_zte_tpd_cover_reads import CoverReaders
from test_zte_tpd_level_reads import CALLBACK, CALLBACK_TYPE, OUTPUT
from test_zte_tpd_gestures import DEVICE, STACK, STOP, arm

FIELDS = {"module_id": 0xcfc, "firmware": 0xd00, "config": 0xd04, "display": 0xd08,
          "i2c": 0xd0c, "spi": 0xd14, "chip": 0xd18, "module": 0xd40,
          "hardware": 0xd68, "status": 0xd90}


class ModuleInfo(CoverReaders):
    functions = ("tp_module_info_read",)
    services = dict.fromkeys(("_printk", "snprintf", "simple_read_from_buffer", "__stack_chk_fail"), 0)

    def cstring(self, address, limit=256):
        data = bytearray()
        for i in range(limit):
            ch = self.uc.mem_read(address + i, 1)[0]
            if not ch:
                return bytes(data)
            data.append(ch)
        raise AssertionError("Unterminated modeled string")

    def callback(self, uc, pc, size, context):
        assert self.x(0) == DEVICE
        self.events.append(("init",))
        uc.mem_write(DEVICE + FIELDS["firmware"], struct.pack("<I", 0x1234))
        uc.reg_write(arm.UC_ARM64_REG_X0, 0)

    def interrupt(self, uc, number, context):
        pc = uc.reg_read(arm.UC_ARM64_REG_PC)
        word, = struct.unpack("<I", uc.mem_read(pc, 4))
        immediate = (word >> 5) & 0xffff
        assert number == 7 and word & 0xffe0001f == 0xd4200000
        if immediate == 0x5512:
            self.trap = (immediate,)
            uc.emu_stop()
        else:
            super().interrupt(uc, number, context)

    def service(self, uc, pc, size, context):
        if pc == CALLBACK:
            return
        name = self.stubs[pc]
        x, y, z, w = (self.x(i) for i in range(4))
        result = 0
        if name == "snprintf":
            assert y <= 200
            fmt = self.cstring(z)
            values = iter((w, self.x(4), self.x(5)))
            def substitute(match):
                value = next(values)
                kind = match.group(1)
                if kind == b"s":
                    return self.cstring(value)
                value &= 0xffffffff
                if kind == b"x":
                    return f"{value:x}".encode()
                return str(value if value < 0x80000000 else value - 0x100000000).encode()
            output = re.sub(rb"%([sxd])", substitute, fmt)
            if y:
                uc.mem_write(x, output[:y-1] + b"\0")
            self.events.append(("format", fmt.decode(), y, output.hex()))
            result = len(output)
        elif name == "simple_read_from_buffer":
            dest, count, offset, source = (self.x(i) for i in range(4))
            length = self.x(4)
            pos = int.from_bytes(uc.mem_read(offset, 8), "little")
            assert dest == OUTPUT and pos == 0 and length <= 512
            result = min(count, length)
            # Only the initialized 200-byte formatting buffer is inspected.
            assert result <= 200
            if result:
                uc.mem_write(dest, bytes(uc.mem_read(source, result)))
            uc.mem_write(offset, struct.pack("<Q", result))
            self.events.append(("read", count, length))
        elif name == "__stack_chk_fail":
            raise AssertionError("Stack check failed")
        elif name != "_printk":
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result)

    def run(self, mask, long_names, presence, count, offset):
        uc = self.uc
        self.events, self.trap = [], None
        uc.mem_write(DEVICE, bytes(0x2000))
        for field, val in {"module_id": 0x123, "firmware": 0xfffffff0,
                           "config": 0x456 if mask & 4 else 0,
                           "display": 0x789 if mask & 8 else 0,
                           "i2c": 0x38 if mask & 1 else 0,
                           "spi": 4 if mask & 2 else 0}.items():
            uc.mem_write(DEVICE + FIELDS[field], struct.pack("<I", val))
        for field, text in (("module", b"module"), ("chip", b"chip"),
                            ("hardware", b"hardware" if mask & 16 else b""),
                            ("status", b"ready" if mask & 32 else b"")):
            if long_names and text:
                text = text[:1] * 39
            uc.mem_write(DEVICE + FIELDS[field], text + b"\0")
        uc.mem_write(DEVICE + 0xe20, struct.pack("<Q", CALLBACK if presence else 0))
        uc.mem_write(CALLBACK - 4, struct.pack("<II", CALLBACK_TYPE ^ (presence == 2), 0xd65f03c0))
        uc.mem_write(OUTPUT, bytes([0xa5]) * 0x1000)
        uc.mem_write(OUTPUT + 0x200, struct.pack("<Q", offset))
        uc.mem_write(STACK + 0x1000 + 1808, struct.pack("<Q", 0x123456789abcdef0))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK + 0x1000)
        for reg, val in ((arm.UC_ARM64_REG_X0, 0), (arm.UC_ARM64_REG_X1, OUTPUT),
                         (arm.UC_ARM64_REG_X2, count), (arm.UC_ARM64_REG_X3, OUTPUT + 0x200),
                         (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.fn["tp_module_info_read"][0], STOP, count=10000)
        assert self.trap or uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (None if self.trap else self.x(0), bytes(uc.mem_read(OUTPUT, 200)),
                int.from_bytes(uc.mem_read(OUTPUT + 0x200, 8), "little"),
                tuple(self.events), self.trap, bytes(uc.mem_read(DEVICE, 0x2000)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--report-only", action="store_true")
    a = p.parse_args()
    stock, candidate = (ModuleInfo(path) for path in (a.stock, a.candidate))
    count = calls = cfi = overflow = 0
    differences = []
    for case in itertools.product(range(64), (False, True), (0, 1, 2), (0, 8, 200), (0, 1)):
        x, y = stock.run(*case), candidate.run(*case)
        if case[-1]:
            assert x[:1] == (0,) and not x[3] and not x[4]
        elif case[2] == 2:
            assert x[4] == (0x8228, True, CALLBACK_TYPE)
        if x != y:
            differences.append(dict(case=case, stock_trap=x[4], candidate_trap=y[4],
                                    stock_return=x[0], candidate_return=y[0],
                                    stock_events=x[3], candidate_events=y[3]))
        count += 1
        calls += ("init",) in x[3]
        cfi += bool(x[4] and x[4][0] == 0x8228)
        overflow += bool(x[4] and x[4][0] == 0x5512)
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-len(differences), match=not differences,
                          differences=len(differences), examples=differences[:3], callback_cases=calls,
                          cfi_trap_cases=cfi, overflow_cases=overflow, device_access=False,
                          scope="Module information with modeled formatting, callback and user reads."), indent=2))
    if differences and not a.report_only:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
