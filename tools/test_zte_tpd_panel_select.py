#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare device-tree panel selection with mocked OF and DRM services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from test_zte_tpd_buffer_copy import BufferCopy, MEM, STACK, STOP, arm
from test_zte_tpd_panel_register import cstring
from test_zte_tpd_static_config import put

DEV, ROOT, NODES, NAMES, GLOBAL = (MEM+x for x in (0x1000, 0x2000, 0x3000, 0x4000, 0x5000))


class PanelSelect(BufferCopy):
    extra_stubs = ("of_count_phandle_with_args", "__of_parse_phandle_with_args",
                   "of_drm_find_panel", "of_node_put", "strncpy", "__stack_chk_fail")
    data_symbols = {"DEVICE_NODE_NAME": GLOBAL, "active_panel": GLOBAL+0x100}

    def __init__(self, path):
        super().__init__(path, 0, "syna_ts_check_dt")
        with path.open("rb") as f:
            elf = ELFFile(f)
            syms = elf.get_section_by_name(".symtab")
            def location(name, fallback):
                sym = (syms.get_symbol_by_name(name) or [None])[0]
                if not sym or not isinstance(sym["st_shndx"], int):
                    return fallback
                section = elf.get_section(sym["st_shndx"]).name
                return {".bss": 0x700000, ".data": 0x800000}[section] + sym["st_value"]
            self.name = location("DEVICE_NODE_NAME", GLOBAL)
            self.active = location("active_panel", GLOBAL+0x100)
        self.puts = []

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        args = [uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(6)]
        x, y, z, w, v, out = args
        result = 0
        if name == "of_count_phandle_with_args":
            assert x == ROOT and cstring(uc, y) == b"panel" and z == 0
            self.calls.append(("count",))
            result = self.count
        elif name == "__of_parse_phandle_with_args":
            assert x == ROOT and cstring(uc, y) == b"panel" and z == w == 0
            self.calls.append(("parse", v))
            if self.states[v] == "absent":
                result = -22
            else:
                put(uc, out, "<Q", NODES+v*0x100)
        elif name == "of_drm_find_panel":
            idx = (x-NODES)//0x100 if x else None
            self.calls.append(("find", idx))
            state = self.states[idx] if idx is not None else "absent"
            result = {"absent": -19, "missing": -19, "defer": -517,
                      "other": -22, "ready": MEM+0x9000+(idx or 0)*0x100}[state]
        elif name == "of_node_put":
            self.puts.append(x)
        elif name == "strncpy":
            assert x == self.name and z == 100
            source = cstring(uc, y)[:z]
            uc.mem_write(x, source+bytes(z-len(source)))
            result = x
        elif name == "_printk":
            fmt = cstring(uc, x)
            assert cstring(uc, y) == b"syna_ts_check_dt"
            assert cstring(uc, z) == b"syna_ts_check_dt"
            self.calls.append(("log", fmt.decode(), cstring(uc, w).decode() if b"node =" in fmt else None))
        elif name == "__stack_chk_fail":
            raise ValueError("Stack check failed")
        else:
            raise ValueError("Unexpected service " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run_case(self, states, count=None, present=True):
        uc = self.uc
        self.states, self.count = states, len(states) if count is None else count
        self.calls, self.puts = [], []
        uc.mem_write(DEV, bytes(0x400))
        put(uc, DEV+0x2e8, "<Q", ROOT)
        uc.mem_write(self.name, b"old"+bytes(97))
        put(uc, self.active, "<Q", MEM+0x9800)
        for i in range(len(states)):
            put(uc, NODES+i*0x100, "<Q", NAMES+i*0x100)
            text = ("panel"+str(i)).encode()+bytes(1)
            uc.mem_write(NAMES+i*0x100, text)
        for reg, value in ((arm.UC_ARM64_REG_X0, DEV if present else 0),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK+0xfff0),
                           (arm.UC_ARM64_REG_SP_EL0, MEM+0xa000)):
            uc.reg_write(reg, value)
        put(uc, MEM+0xa710, "<Q", 0x12345678)
        uc.emu_start(self.start, STOP, count=10000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Panel selection did not return")
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                bytes(uc.mem_read(self.name, 100)), bytes(uc.mem_read(self.active, 8)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = (PanelSelect(path) for path in (a.stock, a.candidate))
    count = 0
    states = ("absent", "missing", "defer", "other", "ready")
    for length in range(4):
        for case in itertools.product(states, repeat=length):
            old, new = stock.run_case(case), candidate.run_case(case)
            assert old == new, (case, old, new)
            parsed = [c[1] for c in new[1] if c[0] == "parse" and case[c[1]] != "absent"]
            # With CONFIG_OF_DYNAMIC disabled, of_node_put is an inline no-op.
            if "of_node_put" in candidate.stubs.values():
                assert candidate.puts == [NODES+i*0x100 for i in parsed]
            assert not stock.puts
            count += 1
    for n in (-517, -19, 0):
        assert stock.run_case((), count=n) == candidate.run_case((), count=n)
        count += 1
    result, calls, _, _ = candidate.run_case((), present=False)
    assert result == 0xffffffed and not calls
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, null_device_safety_cases=1,
                          device_access=False,
                          scope="Mock OF and DRM selection. Candidate releases parsed nodes when reference counting is enabled; stock has no explicit put."), indent=2))


if __name__ == "__main__":
    main()
