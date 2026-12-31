#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare TouchComm v1 detection with mocked transport and kernel services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from test_zte_tpd_static_config import StaticConfig, TCM, TRANSPORT, DATA, put, CALLBACK
from test_zte_tpd_buffer_copy import CODE, MEM, STACK, STOP, arm
from test_zte_tpd_dev_probe import TASK

ALLOC = MEM + 0xe000
MANAGED = MEM + 0x6000
CALLBACKS = ("syna_tcm_v1_read_message", "syna_tcm_v1_write_message",
             "syna_tcm_v1_terminate", "syna_tcm_v1_set_up_max_rw_size",
             "syna_tcm_v1_check_max_rw_size")


class Detect(StaticConfig):
    extra_stubs = ("syna_request_managed_device", "syna_tcm_buf_lock", "syna_tcm_buf_unlock",
                   "syna_tcm_v1_write_message", "syna_tcm_v1_parse_idinfo",
                   "syna_tcm_v1_check_max_rw_size", "__stack_chk_fail")

    def __init__(self, path):
        super().__init__(path, "syna_tcm_v1_detect")
        self.uc.mem_map(TASK, 0x80000)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, TASK)
        put(self.uc, TASK+0x710, "<Q", 0x12345678)
        self.uc.mem_write(CALLBACK-4, struct.pack("<II", 0x28a4201f, 0xd65f03c0))
        self.stubs[CALLBACK] = "transport_read"
        self.names = {}
        with path.open("rb") as f:
            elf = ELFFile(f)
            for sym in elf.get_section_by_name(".symtab").iter_symbols():
                idx = sym["st_shndx"]
                if isinstance(idx, int) and elf.get_section(idx).name == ".text":
                    self.names.setdefault(CODE+sym["st_value"], set()).add(sym.name)

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z, w, v, delay = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(6))
        result = 0
        def mutex(op, address):
            self.calls.append((op, address))
        def depth(buf):
            return uc.mem_read(buf+0x40, 1)[0]
        if name == "_printk":
            pass
        elif name == "__stack_chk_fail":
            raise ValueError("Stack check failed")
        elif name in ("mutex_lock", "mutex_unlock"):
            mutex(name, x)
        elif name == "syna_tcm_buf_lock":
            mutex("mutex_lock", x+0x10)
            put(uc, x+0x40, "<B", (depth(x)+1) & 255)
        elif name == "syna_tcm_buf_unlock":
            put(uc, x+0x40, "<B", (depth(x)-1) & 255)
            mutex("mutex_unlock", x+0x10)
        elif name == "syna_request_managed_device":
            available = bool(self.case["devices"] & (1 << self.index))
            self.index += 1
            self.calls.append((name, available))
            result = MANAGED if available else 0
        elif name == "devm_kmalloc":
            self.calls.append((name, x, y, z))
            if x != MANAGED or y != 54:
                raise ValueError("Unexpected allocation")
            if not self.case["fail_alloc"]:
                result = ALLOC
                uc.mem_write(result, bytes(y))
        elif name == "devm_kfree":
            self.calls.append((name, x, y))
        elif name == "memset":
            if z > 96:
                raise ValueError("Unexpected memset")
            uc.mem_write(x, bytes([y & 255])*z)
            result = x
        elif name == "transport_read":
            self.calls.append((name, x, y, z))
            result = self.case["read_result"]
            if result >= 0:
                data = bytearray(range(54))
                data[0], data[1] = self.case["header"], self.case["report"]
                data[6:9] = b"ZZZ"
                data[14:17] = b"ZZZ"
                uc.mem_write(y, bytes(data))
        elif name == "syna_tcm_v1_write_message":
            self.calls.append((name, x, y & 255, z, w, bool(v), delay & 0xffffffff))
            result = self.case["write_result"]
        elif name == "syna_tcm_v1_parse_idinfo":
            self.calls.append((name, x, y, z, w))
            result = self.case["parse_result"]
        elif name == "syna_tcm_v1_check_max_rw_size":
            self.calls.append((name, x))
            result = self.case["check_result"]
        else:
            raise ValueError("Unexpected service " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run_detect(self, case):
        self.case, self.calls, self.index, self.trapped = case, [], 0, False
        uc = self.uc
        uc.mem_write(TCM, bytes(0x400))
        uc.mem_write(TRANSPORT, bytes(0x40))
        uc.mem_write(DATA, bytes([0xcc])*96)
        uc.mem_write(ALLOC, bytes([0xcc])*96)
        put(uc, TCM+0x48, "<Q", TRANSPORT if case["transport"] else 0)
        put(uc, TRANSPORT+0x20, "<Q", CALLBACK if case["read_ptr"] else 0)
        put(uc, TCM+0x240, "<QII", DATA if case["ptr"] else 0, case["capacity"], 3)
        put(uc, TCM+9, "<B", case["firmware"])
        put(uc, TCM+0x1ec, "<I", 13)
        put(uc, TCM+0x20c, "<I", 20)
        put(uc, TCM+0x200, "<I", case["continuation"])
        put(uc, TCM+0x380, "<BxHBB", case["predict"], case["marker"], case["enabled"], case["byte"])
        for reg, value in ((arm.UC_ARM64_REG_X0, TCM if case["present"] else 0),
                           (arm.UC_ARM64_REG_X1, int(case["quick"])),
                           (arm.UC_ARM64_REG_X2, int(case["reinit"])),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK+0xfff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.start, STOP, count=30000)
        if self.trapped or uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Detection did not return")
        callbacks = []
        for i, name in enumerate(CALLBACKS):
            addr = struct.unpack("<Q", uc.mem_read(TCM+0x390+8*i, 8))[0]
            if not addr:
                callbacks.append(None)
            elif self.stubs.get(addr) == name or name in self.names.get(addr, ()):
                callbacks.append(name)
            else:
                raise ValueError(f"Unexpected callback at {addr:#x}, expected {name}")
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                bytes(uc.mem_read(TCM, 0x390)), callbacks,
                bytes(uc.mem_read(DATA, 96)), bytes(uc.mem_read(ALLOC, 96)))


def cases():
    base = dict(present=True, quick=False, reinit=False, capacity=54, ptr=True, devices=7,
                fail_alloc=False, transport=True, read_ptr=True, read_result=0, header=0xa5,
                report=1, firmware=0, write_result=0, parse_result=0, check_result=0,
                predict=0, continuation=0, marker=0, enabled=0, byte=0)
    for present, quick, reinit in itertools.product((False, True), repeat=3):
        yield dict(base, present=present, quick=quick, reinit=reinit)
    for cap, ptr, devices, fail, transport, read_ptr in itertools.product(
            (0, 3, 53, 54, 80), (False, True), range(4), (False, True), (False, True), (False, True)):
        if not ptr and cap >= 54:
            continue  # Stock would memset a null pointer.
        yield dict(base, capacity=cap, ptr=ptr, devices=devices, fail_alloc=fail,
                   transport=transport, read_ptr=read_ptr)
    for read_result, header, report, firmware, reinit, write, parse, check in itertools.product(
            (-5, 0, 1), (0, 0xa5), (1, 0x10), (0, 1), (False, True), (-5, 0), (-5, 0), (-5, 0)):
        yield dict(base, read_result=read_result, header=header, report=report, firmware=firmware,
                   reinit=reinit, write_result=write, parse_result=parse, check_result=check)
    for flag, size, enabled, marker, byte, cap in itertools.product(
            (0, 1, 2), (0, 1, 9, 47, 49, 0xffffffff), (0, 1, 2), (0, 0x5a5a), (0, 0x5a), (54, 80)):
        yield dict(base, predict=flag, continuation=size, enabled=enabled, marker=marker, byte=byte, capacity=cap)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = [Detect(path) for path in (a.stock, a.candidate)]
    count, failed, examples = 0, 0, []
    for case in cases():
        old, new = stock.run_detect(case), candidate.run_detect(case)
        count += 1
        if old != new:
            failed += 1
            if len(examples) < 3:
                examples.append(dict(case=case, stock_result=old[0], candidate_result=new[0],
                    stock_calls=old[1], candidate_calls=new[1], same_state=old[2]==new[2],
                    same_callbacks=old[3]==new[3], same_data=old[4:]==new[4:]))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-failed, match=not failed, examples=examples,
                          device_access=False,
                          scope="Mocked transport, allocation, callbacks, prediction and failure paths. Locks are simulated."), indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
