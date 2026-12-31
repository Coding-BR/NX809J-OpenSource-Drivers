#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the flash-address reader with mocked transport and allocation."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from test_zte_tpd_buffer_copy import BufferCopy, CODE, MEM, STACK, STUB, STOP, arm
from test_zte_tpd_static_config import put

TCM, BUF, OLD, NEW, DEVICE = (MEM+x for x in (0x1000, 0x2000, 0x3000, 0x4000, 0x5000))
TASK = 0xb00000


class FlashCaller(BufferCopy):
    extra_stubs = ("syna_tcm_set_up_flash_access", "syna_tcm_switch_fw_mode",
                   "syna_tcm_read_flash", "__mutex_init", "__stack_chk_fail")
    data_symbols = {"dummy_lock_key": MEM+0x7000}

    def __init__(self, path):
        super().__init__(path, 0, "syna_tcm_read_flash_address")
        uc = self.uc
        uc.mem_map(TASK, 0x10000)
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, TASK)
        put(uc, TASK+0x710, "<Q", 0x12345678)
        # Stock has locally resolved branches without ELF relocations.
        with path.open("rb") as f:
            elf = ELFFile(f)
            syms = elf.get_section_by_name(".symtab")
            selected = (syms.get_symbol_by_name("syna_tcm_read_flash_address") or [])[0]
            targets = {CODE+s["st_value"]: n for n in self.extra_stubs
                       for s in syms.get_symbol_by_name(n) or []
                       if s["st_shndx"] == selected["st_shndx"]}
            for pc in range(self.start, self.start+selected["st_size"], 4):
                word, = struct.unpack("<I", uc.mem_read(pc, 4))
                if word & 0xfc000000 != 0x94000000:
                    continue
                delta = word & 0x03ffffff
                if delta & 0x02000000:
                    delta -= 0x04000000
                target = pc+delta*4
                if target in targets:
                    stub = STUB+0xc00+4*len(self.stubs)
                    self.stubs[stub] = targets[target]
                    uc.mem_write(stub, struct.pack("<I", 0xd65f03c0))
                    uc.mem_write(pc, struct.pack("<I", 0x94000000 | (((stub-pc)>>2) & 0x03ffffff)))

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z, w, v = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(5))
        result = 0
        if name in ("_printk", "__mutex_init"):
            pass
        elif name == "__stack_chk_fail":
            raise ValueError("Stack check failed")
        elif name == "memset":
            assert z <= 0x1000
            uc.mem_write(x, bytes([y & 255])*z)
            result = x
        elif name == "syna_tcm_set_up_flash_access":
            assert x == TCM and y != 0
            self.calls.append(("setup", z & 0xffffffff, w & 0xffffffff))
            result = self.case["setup"]
            if result >= 0:
                for off, fmt, val in ((0x20, "<Q", TCM+0xe0), (0x28, "<I", 8),
                                      (0x2c, "<I", 4), (0x30, "<I", 12),
                                      (0x3c, "<I", 16), (0x88, "<B", 1)):
                    put(uc, y+off, fmt, val)
        elif name == "syna_tcm_switch_fw_mode":
            assert x == TCM
            self.calls.append(("switch", y & 255, z & 0xffffffff))
        elif name == "syna_tcm_read_flash":
            assert x == TCM
            self.calls.append(("read", y & 0xffffffff, z, w & 0xffffffff, v & 0xffffffff))
            result = self.case["read"]
        elif name == "syna_request_managed_device":
            available = self.case["managed"][min(self.index, len(self.case["managed"])-1)]
            self.index += 1
            self.calls.append(("managed", available))
            result = DEVICE if available else 0
        elif name == "devm_kmalloc":
            assert x == DEVICE
            self.calls.append(("alloc", y, z & 0xffffffff))
            result = 0 if self.case["alloc_fail"] else NEW
        elif name == "devm_kfree":
            self.calls.append(("free", x, y))
        else:
            raise ValueError("Unexpected service " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run_case(self, case):
        uc = self.uc
        self.case, self.calls, self.index = case, [], 0
        uc.mem_write(TCM, bytes(0x400))
        put(uc, TCM+9, "<B", case["mode"])
        old = OLD if case["old"] else 0
        uc.mem_write(BUF, bytes(0x48))
        put(uc, BUF, "<QII", old, case["capacity"], 3)
        for addr in (OLD, NEW):
            uc.mem_write(addr, bytes([0xcc])*0x100)
        args = (TCM if case["device"] else 0, 0x1234, case["length"],
                BUF if case["buffer"] else 0, case["timeout"])
        for i, v in enumerate(args):
            uc.reg_write(arm.UC_ARM64_REG_X0+i, v)
        for reg, val in ((arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK+0xfff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.start, STOP, count=20000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Flash reader did not return")
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                bytes(uc.mem_read(BUF, 0x10)), bytes(uc.mem_read(OLD, 0x100)),
                bytes(uc.mem_read(NEW, 0x100)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = (FlashCaller(path) for path in (a.stock, a.candidate))
    count = 0
    for mode, setup, read, length, capacity, old, managed, fail, timeout in itertools.product(
            (1, 2, 11), (-5, 0), (-5, 0), (0, 1, 32, 64), (0, 32, 64),
            (False, True), ((True,), (False,), (True, False), (False, True)), (False, True), (0, 100)):
        if not old and capacity >= length and length:
            continue  # Stock would write through a null buffer.
        case = dict(mode=mode, setup=setup, read=read, length=length, capacity=capacity,
                    old=old, managed=managed, alloc_fail=fail, timeout=timeout,
                    device=True, buffer=True)
        x, y = stock.run_case(case), candidate.run_case(case)
        assert x == y, (case, x[:3], y[:3])
        count += 1
    base = dict(mode=11, setup=0, read=0, length=1, capacity=1, old=True,
                managed=(True,), alloc_fail=False, timeout=0, device=True, buffer=True)
    for key in ("device", "buffer"):
        case = dict(base, **{key: False})
        assert stock.run_case(case) == candidate.run_case(case)
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope="Mock flash reads, allocation and mode changes. Only this caller owns a typed descriptor; other callers remain unaudited."),
                     indent=2))


if __name__ == "__main__":
    main()
