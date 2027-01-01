#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare touchscreen log delivery and accounting with modeled kernel services."""
import argparse
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import re
import struct

from elftools.elf.elffile import ELFFile
from test_zte_tpd_gestures import Touch, DEVICE, STACK, STOP, TICKS, STRINGS, arm

BUF, CLIENT, RODATA = 0xb00000, 0xc00000, 0xe00000
COUNT, TIMER, N = 0xab8, 0xb50, 19
MASK = (1 << 64) - 1
FORMAT = re.compile(rb"%(?:l)?[dsxu]|%%")


class Notify(Touch):
    functions = ("tpd_zlog_record_notify",)
    services = dict.fromkeys(("_printk", "jiffies_to_msecs", "memset", "snprintf",
                              "strlen", "strnlen", "tpd_zlog_register",
                              "zlog_client_record", "zlog_client_notify", "__fortify_panic"), 0)
    extra_data = ("tpd_cdev", "zlog_tp_dev")
    extra_sections = ((".rodata", RODATA),)

    def __init__(self, path):
        super().__init__(path)
        self.uc.mem_map(BUF, 0x3000)
        # Relocate only the metadata object used by this function.
        with path.open("rb") as f:
            elf = ELFFile(f)
            syms = elf.get_section_by_name(".symtab")
            obj, = syms.get_symbol_by_name("zlog_tp_dev")
            offsets = set()
            for section in elf.iter_sections():
                if section["sh_type"] != "SHT_RELA" or section["sh_info"] != obj["st_shndx"]:
                    continue
                for rel in section.iter_relocations():
                    offset = rel["r_offset"] - obj["st_value"]
                    if not 0 <= offset < obj["st_size"]:
                        continue
                    sym = syms.get_symbol(rel["r_info_sym"])
                    assert rel["r_info_type"] == 257
                    assert elf.get_section(sym["st_shndx"]).name == ".rodata.str1.1"
                    addr = STRINGS + sym["st_value"] + rel["r_addend"]
                    self.uc.mem_write(self.symbols["zlog_tp_dev"]+offset, struct.pack("<Q", addr))
                    offsets.add(offset)
            assert offsets == {8, 16, 24, 32}

    def x(self, i):
        return self.uc.reg_read(arm.UC_ARM64_REG_X0+i)

    def string(self, addr, limit=4096):
        data = bytearray()
        for i in range(limit):
            c = self.uc.mem_read(addr+i, 1)[0]
            if not c:
                return bytes(data)
            data.append(c)
        raise AssertionError("Unterminated string")

    def formatted(self, fmt, first):
        args = iter(self.x(i) for i in range(first, 8))
        def sub(match):
            spec = match.group()
            if spec == b"%%":
                return b"%"
            val = next(args)
            if spec == b"%s":
                return self.string(val)
            if spec == b"%lu":
                return str(val).encode()
            val &= 0xffffffff
            if spec == b"%d":
                return str(val-(1 << 32) if val & (1 << 31) else val).encode()
            if spec == b"%u":
                return str(val).encode()
            if spec == b"%x":
                return ("%x" % val).encode()
            raise AssertionError(spec)
        return FORMAT.sub(sub, fmt)

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z = (self.x(i) for i in range(3))
        result = 0
        if name == "jiffies_to_msecs":
            result = (x*4) & 0xffffffff
        elif name in ("strlen", "strnlen"):
            result = len(self.string(x, min(y, 4096) if name == "strnlen" else 4096)) if name == "strlen" else self.bounded_len(x, y)
        elif name == "memset":
            if z:
                uc.mem_write(x, bytes([y & 255])*z)
            result = x
        elif name == "snprintf":
            data = self.formatted(self.string(z), 3)
            if y:
                uc.mem_write(x, data[:y-1]+b"\0")
            result = len(data)
        elif name == "zlog_client_record":
            self.events.append(("record", x, self.formatted(self.string(y), 2)))
        elif name == "zlog_client_notify":
            self.events.append(("notify", x, y & 0xffffffff))
        elif name == "tpd_zlog_register":
            self.events.append(("register", x))
            uc.mem_write(DEVICE+0xa48, struct.pack("<Q", CLIENT))
            uc.mem_write(DEVICE+0xbe8, struct.pack("<Q", BUF))
            uc.mem_write(DEVICE+0xbf0, b"\1")
        elif name == "__fortify_panic":
            raise AssertionError("Unexpected fortify panic")
        elif name != "_printk":
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def bounded_len(self, addr, limit):
        for i in range(min(limit, 4096)):
            if not self.uc.mem_read(addr+i, 1)[0]:
                return i
        return min(limit, 4096)

    def run(self, index, count, elapsed, reset, now, message):
        uc = self.uc
        self.events = []
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(self.symbols["tpd_cdev"], struct.pack("<Q", DEVICE))
        uc.mem_write(TICKS, struct.pack("<Q", now))
        uc.mem_write(BUF, message+b"\0"+bytes(2048-len(message)-1))
        for addr, val in ((0xa48, CLIENT), (0xbe8, BUF), (0xbf8, (now-reset)&MASK),
                          (COUNT+8*index, count), (TIMER+8*index, (now-elapsed)&MASK)):
            uc.mem_write(DEVICE+addr, struct.pack("<Q", val))
        uc.mem_write(DEVICE+0xbf0, b"\1")
        uc.mem_write(DEVICE+0xd00, struct.pack("<I", 0x12345678))
        uc.mem_write(STACK+0x1000+1808, struct.pack("<Q", 0x123456789abcdef0))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK+0x1000)
        for reg, val in ((arm.UC_ARM64_REG_X0, index), (arm.UC_ARM64_REG_X30, STOP),
                         (arm.UC_ARM64_REG_SP, STACK+0x3ff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.fn["tpd_zlog_record_notify"][0], STOP, count=30000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (tuple(self.events), bytes(uc.mem_read(DEVICE+COUNT, 16*N)),
                bytes(uc.mem_read(BUF, 2048)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    p.add_argument("--report-only", action="store_true")
    a = p.parse_args()
    old, new = (Notify(path) for path in (a.stock, a.candidate))
    cases = itertools.product(range(1, 19), (0, 1, 9, 10), (0, 14999, 15000, 15001),
                              (0, 49, 50, 51), (100000, 0xfffffffffffffff0), (b"", b"sample"))
    total, failed, examples = 0, 0, []
    delivered, suppressed = Counter(), 0
    for case in cases:
        x, y = old.run(*case), new.run(*case)
        total += 1
        assert not any(x[2])
        if x[0]:
            assert len(x[0]) == 2 and x[0][0][0] == "record" and x[0][1][0] == "notify"
            delivered[case[0]] += 1
        else:
            suppressed += 1
        if x != y:
            failed += 1
            if len(examples) < 5:
                examples.append(dict(case=repr(case), stock_events=repr(x[0]),
                                     candidate_events=repr(y[0]),
                                     counter_differences=[i for i,(a,b) in enumerate(zip(x[1],y[1])) if a != b][:12],
                                     buffer_equal=x[2] == y[2]))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=total, passed=total-failed, match=not failed, differences=failed,
                          delivered_by_event=dict(sorted(delivered.items())), suppressed=suppressed,
                          examples=examples, device_access=False,
                          scope="Log records, notifications, counters and buffers with modeled services."), indent=2))
    if failed and not a.report_only:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
