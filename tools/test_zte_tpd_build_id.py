#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare build-ID test orchestration with mocked identification and buffers."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import re
import struct
from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from test_zte_tpd_static_config import StaticConfig, TCM, TRANSPORT, DATA, put
from test_zte_tpd_buffer_copy import arm, CODE, MEM, STACK, STOP
from test_zte_tpd_config_id import string

PRIMARY, SECONDARY, OUT1, OUT2 = (MEM+n for n in (0x9000, 0x9800, 0xa000, 0xa080))
BUF1, BUF2 = DATA, DATA+0x80
HELPERS = ("syna_tcm_buf_alloc", "syna_pal_mem_cpy", "syna_tcm_testing_0001_check_device_id")


class BuildId(StaticConfig):
    extra_stubs = StaticConfig.extra_stubs + HELPERS + ("syna_tcm_identify", "__stack_chk_fail")

    def __init__(self, path):
        super().__init__(path, "syna_tcm_testing_build_id")
        with path.open("rb") as f:
            elf = ELFFile(f)
            syms = elf.get_section_by_name(".symtab")
            text = elf.get_section_index(".text")
            targets = {CODE+s["st_value"]: s.name for s in syms.iter_symbols()
                       if s["st_shndx"] == text and s["st_info"]["type"] == "STT_FUNC" and s.name in HELPERS}
            length = next(s["st_size"] for s in syms.get_symbol_by_name("syna_tcm_testing_build_id"))
            for pc in range(self.start, self.start+length, 4):
                word, = struct.unpack("<I", self.uc.mem_read(pc, 4))
                if word & 0xfc000000 != 0x94000000:
                    continue
                delta = word & 0x03ffffff
                if delta & 0x02000000:
                    delta -= 0x04000000
                target = pc + delta*4
                if target in targets:
                    self.uc.hook_add(UC_HOOK_CODE, self.direct, targets[target], begin=target, end=target)

    def direct(self, uc, pc, size, name):
        self.operation(uc, name)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def service(self, uc, pc, size, ctx):
        self.operation(uc, self.stubs[pc])

    def operation(self, uc, name):
        r = [uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(5)]
        x, y, z = r[:3]
        result = 0
        if name == "syna_tcm_identify":
            self.calls.append((name, x, z & 0xffffffff))
            uc.mem_write(y, bytes(48))
            uc.mem_write(y+2, b"ABCDEFGHIJKLMNOP")
            put(uc, y+18, "<I", 0x12345678)
            result = self.identify_result
        elif name == "syna_tcm_buf_alloc":
            length = y & 0xffffffff
            self.calls.append(("alloc", x, length))
            result = self.alloc_results[0 if length == 4 else 1]
            if result >= 0:
                put(uc, x, "<QII", BUF1 if length == 4 else BUF2, length, 0)
        elif name == "syna_pal_mem_cpy":
            if x and z:
                source_size, length = r[3] & 0xffffffff, r[4] & 0xffffffff
                if length > y or length > source_size:
                    self.calls.append(("_printk", "\x013[error] %s: Invalid size. src:%d, dest:%d, size to copy:%d\n",
                                       "syna_pal_mem_cpy", (source_size, y, length)))
                else:
                    uc.mem_write(x, bytes(uc.mem_read(z, length)))
            result = x
        elif name == "memcpy":
            if z > 64:
                raise ValueError("Unexpected copy size")
            uc.mem_write(x, bytes(uc.mem_read(y, z)))
            result = x
        elif name == "syna_tcm_testing_0001_check_device_id":
            length = z & 0xffffffff
            self.calls.append(("device_check", length))
            if x and y and length <= 16:
                fw = bytes(uc.mem_read(x, 16)) + b"\0"
                limit = bytes(uc.mem_read(y, length))
                result = int(any(fw[i:i+length] == limit for i in range(17-length)))
        elif name == "_printk":
            fmt, fn = string(uc, x), string(uc, y)
            if "Result = %s" in fmt:
                args = (string(uc, z),)
            elif "%d" in fmt:
                args = tuple(v & 0xffffffff for v in r[2:2+fmt.count("%d")])
            else:
                args = ()
            self.calls.append((name, fmt, fn, args))
        else:
            raise ValueError("Unexpected service " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run_id(self, device, item, dual, identify, allocations, outputs, primary_size,
               secondary_size, primary_match, secondary_match):
        uc = self.uc
        self.calls, self.identify_result, self.alloc_results = [], identify, allocations
        for address, size in ((TRANSPORT, 0x178), (PRIMARY, 0x80), (SECONDARY, 0x80),
                              (OUT1, 0x80), (OUT2, 0x80), (BUF1, 0x100)):
            uc.mem_write(address, bytes(size))
        uc.mem_write(BUF1, bytes([0xa5])*0x100)
        put(uc, TRANSPORT+0x38, "<Q", PRIMARY if outputs[0] else 0)
        put(uc, TRANSPORT+0x40, "<Q", SECONDARY if outputs[1] else 0)
        put(uc, TRANSPORT+0xd8, "<Q", OUT1 if outputs[2] else 0)
        put(uc, TRANSPORT+0xe0, "<Q", OUT2 if outputs[3] else 0)
        put(uc, PRIMARY, "<QI", OUT1+0x40, primary_size)
        put(uc, OUT1+0x40, "<I", 0x12345678 if primary_match else 0xabcdef01)
        put(uc, SECONDARY, "<QI", OUT2+0x40, secondary_size)
        uc.mem_write(OUT2+0x40, b"EFGH\0" if secondary_match else b"ZZZZ\0")
        put(uc, STACK+0x1000+0x710, "<Q", 0x123456789abcdef0)
        for reg, val in ((arm.UC_ARM64_REG_SP_EL0, STACK+0x1000),
                         (arm.UC_ARM64_REG_X0, TCM if device else 0),
                         (arm.UC_ARM64_REG_X1, TRANSPORT if item else 0),
                         (arm.UC_ARM64_REG_X2, dual), (arm.UC_ARM64_REG_X30, STOP),
                         (arm.UC_ARM64_REG_SP, STACK+0xfff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.start, STOP, count=20000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Build ID test did not return")
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                *(bytes(uc.mem_read(addr, size)).hex() for addr, size in
                  ((TRANSPORT+0x10, 1), (OUT1, 16), (OUT2, 16), (BUF1, 0x100))))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    old, new = [BuildId(path) for path in (a.stock, a.candidate)]
    cases = itertools.product((False, True), (False, True), (0, 1), (-5, 0, 7),
            ((0, 0), (-12, 0), (0, -12)), ((False, False, False, False),
             (True, True, True, True), (True, False, True, False), (False, True, False, True)),
            (0, 3, 4), (0, 1, 4, 16, 17), (False, True), (False, True))
    count, failures = 0, []
    for case in cases:
        x, y = old.run_id(*case), new.run_id(*case)
        count += 1
        if x != y and len(failures) < 5:
            failures.append(dict(case=case, stock=x, candidate=y))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count if not failures else None, match=not failures,
                          failures=failures, device_access=False,
                          scope="Mocked identification, allocation, build and device checks, and logs"), indent=2))
    if failures:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
