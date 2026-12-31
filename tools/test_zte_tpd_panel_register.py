#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare panel registration with mocked notifier and logging services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from test_zte_tpd_buffer_copy import BufferCopy, CODE, MEM, STACK, STOP, arm
from test_zte_tpd_static_config import put

TCM, GLOBAL, CALLBACK = MEM+0x8000, 0x910000, 0x920000


def cstring(uc, addr):
    data = bytearray()
    for i in range(512):
        byte = uc.mem_read(addr+i, 1)[0]
        if not byte:
            return bytes(data)
        data.append(byte)
    raise ValueError("Unterminated string")


class PanelRegister(BufferCopy):
    extra_stubs = ("panel_event_notifier_register",)
    data_symbols = {"active_panel": GLOBAL, "syna_ts_panel_notifier_callback": CALLBACK}

    def __init__(self, path):
        super().__init__(path, 0, "syna_ts_register_for_panel_events")
        uc = self.uc
        uc.mem_map(GLOBAL, 0x1000)
        with path.open("rb") as f:
            elf = ELFFile(f)
            syms = elf.get_section_by_name(".symtab")
            panel = (syms.get_symbol_by_name("active_panel") or [None])[0]
            callback = (syms.get_symbol_by_name("syna_ts_panel_notifier_callback") or [None])[0]
            self.panel = GLOBAL
            if panel and isinstance(panel["st_shndx"], int):
                section = elf.get_section(panel["st_shndx"]).name
                self.panel = {".bss": 0x700000, ".data": 0x800000}[section] + panel["st_value"]
            self.callback = (CODE + callback["st_value"] if callback and
                             isinstance(callback["st_shndx"], int) else CALLBACK)

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z, w, v = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(5))
        if name == "panel_event_notifier_register":
            assert (x, y, z, w, v) == (1, 0, self.case["panel"], self.callback, TCM)
            self.calls.append((name, x, y, z, v))
            result = self.case["cookie"]
        elif name == "_printk":
            fmt = cstring(uc, x)
            assert cstring(uc, y) == b"syna_ts_register_for_panel_events"
            cookie, = struct.unpack("<Q", uc.mem_read(TCM+0x550, 8))
            self.calls.append((name, fmt.decode(), z if b"registered for" in fmt else None, cookie))
            result = 17
        else:
            raise ValueError("Unexpected service " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run_case(self, case, present=True):
        uc = self.uc
        self.case, self.calls = case, []
        uc.mem_write(TCM, bytes(0x600))
        put(uc, TCM+0x550, "<Q", case["previous"])
        put(uc, self.panel, "<Q", case["panel"])
        for reg, value in ((arm.UC_ARM64_REG_X0, TCM if present else 0),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK+0xfff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.start, STOP, count=5000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Registration did not return")
        cookie, = struct.unpack("<Q", uc.mem_read(TCM+0x550, 8))
        # The caller ignores the return value of this void function.
        return self.calls.copy(), cookie


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = (PanelRegister(path) for path in (a.stock, a.candidate))
    count = 0
    for panel, cookie, previous in itertools.product((0, MEM+0x100, MEM+0x200),
                                                     (0, MEM+0x300, MEM+0x400),
                                                     (0, MEM+0x500, MEM+0x600)):
        case = dict(panel=panel, cookie=cookie, previous=previous)
        old, new = stock.run_case(case), candidate.run_case(case)
        assert old == new, (case, old, new)
        count += 1
    guards = 0
    for error, previous in itertools.product((0xfffffffffffffff4, 0xffffffffffffffea, 0xffffffffffffffef),
                                             (0, MEM+0x500)):
        calls, cookie = candidate.run_case(dict(panel=0, cookie=error, previous=previous))
        assert len(calls) == 2 and cookie == previous and "Failed to register" in calls[1][1]
        guards += 1
    calls, cookie = candidate.run_case(dict(panel=0, cookie=0, previous=0), present=False)
    assert not calls and cookie == 0
    guards += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True,
                          invalid_input_safety_cases=guards, device_access=False,
                          scope="Mock notifier and logging. Error pointers and null owner are checked only on candidate; stock stores non-null error pointers."),
                     indent=2))


if __name__ == "__main__":
    main()
