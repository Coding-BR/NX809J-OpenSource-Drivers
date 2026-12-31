#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare configuration-ID test orchestration with mocked device services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import re
import struct
from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from test_zte_tpd_static_config import StaticConfig, TCM, TRANSPORT, OUTPUT, DATA, put
from test_zte_tpd_buffer_copy import arm, CODE, MEM, STACK, STOP

LIMIT, BUFFER, EXPECTED = MEM + 0x9000, MEM + 0x9800, MEM + 0xa000


def string(uc, address):
    data = bytearray()
    for i in range(256):
        byte = bytes(uc.mem_read(address+i, 1))[0]
        if not byte:
            return data.decode("ascii")
        data.append(byte)
    raise ValueError("Unterminated string")


class Flow(StaticConfig):
    extra_stubs = StaticConfig.extra_stubs + ("syna_tcm_get_app_info", "syna_tcm_buf_alloc_0",
                   "syna_tcm_testing_0002_check_config_id", "__stack_chk_fail")

    def __init__(self, path):
        super().__init__(path, "syna_tcm_testing_config_id")
        # Stock contains locally resolved calls to duplicate helper functions.
        with path.open("rb") as f:
            elf = ELFFile(f)
            syms = elf.get_section_by_name(".symtab")
            text = elf.get_section_index(".text")
            targets = {CODE+s["st_value"]: s.name for s in syms.iter_symbols()
                       if s["st_shndx"] == text and s["st_info"]["type"] == "STT_FUNC"
                       and s.name in ("syna_tcm_buf_alloc", "syna_pal_mem_cpy",
                                      "syna_tcm_testing_0002_check_config_id", "__stack_chk_fail")}
            size = next(s["st_size"] for s in syms.get_symbol_by_name("syna_tcm_testing_config_id"))
            for pc in range(self.start, self.start + size, 4):
                word, = struct.unpack("<I", self.uc.mem_read(pc, 4))
                if word & 0xfc000000 != 0x94000000:
                    continue
                delta = word & 0x03ffffff
                if delta & 0x02000000:
                    delta -= 0x04000000
                target = pc + delta * 4
                if target in targets:
                    name = targets[target]
                    self.uc.hook_add(UC_HOOK_CODE, self.direct, name, begin=target, end=target)

    def direct(self, uc, pc, size, name):
        self.operation(uc, name)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def operation(self, uc, name):
        x, y, z = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(3))
        result = 0
        if name == "syna_tcm_get_app_info":
            self.calls.append((name, x, z & 0xffffffff))
            uc.mem_write(y, bytes(48))
            uc.mem_write(y+16, b"ABCDEFGHIJKLMNOP")
            result = self.info_result
        elif name in ("syna_tcm_buf_alloc", "syna_tcm_buf_alloc_0"):
            self.calls.append(("alloc", x))
            result = self.alloc_result
            if result >= 0:
                put(uc, x, "<QII", DATA, 16, 0)
        elif name == "syna_pal_mem_cpy":
            if x and z:
                if y < 16:
                    self.calls.append(("_printk", "\x013[error] %s: Invalid size. src:%d, dest:%d, size to copy:%d\n",
                                       "syna_pal_mem_cpy", (16, 16, y)))
                else:
                    uc.mem_write(x, bytes(uc.mem_read(z, 16)))
            result = x
        elif name == "syna_tcm_testing_0002_check_config_id":
            size = uc.reg_read(arm.UC_ARM64_REG_X2) & 0xffffffff
            self.calls.append(("check", size))
            if x and y:
                result = int(size >= 0x80000000 or bytes(uc.mem_read(x, size+1)) == bytes(uc.mem_read(y, size+1)))
        elif name == "_printk":
            fmt, fn = string(uc, x), string(uc, y)
            if "Result = %s" in fmt:
                self.calls.append((name, fmt, fn, string(uc, z)))
            elif "Invalid size" in fmt:
                self.calls.append((name, fmt, fn, tuple(uc.reg_read(arm.UC_ARM64_REG_X0+i) & 0xffffffff for i in (2, 3, 4))))
            else:
                self.calls.append((name, fmt, fn))
        elif name == "memcpy":
            count = uc.reg_read(arm.UC_ARM64_REG_X2)
            if count > 256:
                raise ValueError("Unexpected copy size")
            uc.mem_write(x, bytes(uc.mem_read(y, count)))
            result = x
        else:
            raise ValueError("Unexpected service " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def service(self, uc, pc, size, ctx):
        return self.operation(uc, self.stubs[pc])

    def run_flow(self, device, item, dual, info, alloc, output, limit, size, mismatch, previous):
        uc = self.uc
        self.calls, self.info_result, self.alloc_result = [], info, alloc
        uc.mem_write(TRANSPORT, bytes(0x178))
        uc.mem_write(LIMIT, bytes(0x40))
        uc.mem_write(BUFFER, bytes(0x48))
        uc.mem_write(DATA, bytes([0xa5])*32)
        uc.mem_write(EXPECTED, b"ABCDEFGHIJKLMNOP\0" if not mismatch else b"ABCDxFGHIJKLMNOP\0")
        put(uc, TRANSPORT+0x10, "<B", previous)
        put(uc, TRANSPORT+0x38, "<Q", LIMIT if limit else 0)
        put(uc, TRANSPORT+0xd8, "<Q", BUFFER if output else 0)
        put(uc, LIMIT, "<QI", EXPECTED, size)
        put(uc, STACK+0x1000+0x710, "<Q", 0x123456789abcdef0)
        for reg, val in ((arm.UC_ARM64_REG_SP_EL0, STACK+0x1000),
                         (arm.UC_ARM64_REG_X0, TCM if device else 0),
                         (arm.UC_ARM64_REG_X1, TRANSPORT if item else 0),
                         (arm.UC_ARM64_REG_X2, dual), (arm.UC_ARM64_REG_X30, STOP),
                         (arm.UC_ARM64_REG_SP, STACK+0xfff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.start, STOP, count=20000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Configuration test did not return")
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                bytes(uc.mem_read(TRANSPORT+0x10, 1)).hex(),
                bytes(uc.mem_read(BUFFER, 16)).hex(), bytes(uc.mem_read(DATA, 32)).hex())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    old, new = [Flow(path) for path in (a.stock, a.candidate)]
    cases = itertools.product((False, True), (False, True), (0, 1), (-5, 0, 7),
                              (-12, 0), (False, True), (False, True), (0, 1, 16),
                              (False, True), (0, 1))
    count, failures = 0, []
    for case in cases:
        x, y = old.run_flow(*case), new.run_flow(*case)
        count += 1
        if x != y and len(failures) < 5:
            failures.append(dict(case=case, stock=x, candidate=y))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, match=not failures, failures=failures,
                          passed=count if not failures else None, device_access=False,
                          scope="Mocked application info, allocation, comparison and logging"), indent=2))
    if failures:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
