#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare root-attach CPU information dispatch with modeled DSP replies."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from test_fastrpc_create_arm64 import CreateModule, verify_create_layout
from test_fastrpc_ioctl_arm64 import read_commands
from test_soc_fan_emulation import MASK, arm

LAYOUT = {
    "nx_layout_channel_cpuinfo": 0xfa78, "nx_layout_channel_cpuinfo_status": 0xc9d5,
    "nx_layout_cpuinfo_handle": 2, "nx_layout_cpuinfo_scalar": 0x1010000,
    "nx_layout_pd_root": 1,
}


def verify_layout(path):
    verify_create_layout(path)
    with path.open("rb") as f:
        elf = ELFFile(f)
        table = elf.get_section_by_name(".symtab")
        for name, expected in LAYOUT.items():
            sym, = table.get_symbol_by_name(name)
            data = elf.get_section(sym["st_shndx"]).data()
            pos = sym["st_value"]
            if int.from_bytes(data[pos:pos + 8], "little") != expected:
                raise ValueError("Unexpected layout: " + name)


class CpuinfoModule(CreateModule):
    def __init__(self, path):
        super().__init__(path)
        addr = self.symbols["fastrpc_internal_invoke"]
        self.internal[addr] = "fastrpc_internal_invoke"
        self.uc.hook_add(UC_HOOK_CODE, self.internal_service, begin=addr, end=addr)

    def internal_service(self, uc, pc, size, ctx):
        name = self.internal[pc]
        a, b, c = (self.x(i) for i in range(3))
        if name == "fastrpc_init_attach":
            assert a == self.user and b == LAYOUT["nx_layout_pd_root"]
            self.events.append((name, b))
            self.u64(self.channel + LAYOUT["nx_layout_channel_cpuinfo"], self.cpuinfo)
            self.byte(self.channel + LAYOUT["nx_layout_channel_cpuinfo_status"], int(self.cached))
            self.u32(self.user + 0x274, 0x55)
            result = self.attach_error
        elif name == "fastrpc_internal_invoke":
            assert a == self.user and b == 1
            handle, scalar, args = self.read(c, 4), self.read(c + 4, 4), self.read(c + 8, 8)
            assert (handle, scalar) == (LAYOUT["nx_layout_cpuinfo_handle"], LAYOUT["nx_layout_cpuinfo_scalar"])
            ptr = self.read(args, 8)
            assert self.read(args + 8, 8) == 8 and self.read(args + 16, 4) == 0xffffffff
            self.events.append((name, b, handle, scalar, self.read(ptr, 8)))
            result = self.cpu_error
        else:
            return super().internal_service(uc, pc, size, ctx)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "layout"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    verify_layout(a.layout)
    cmd = read_commands(a.layout)["INIT_ATTACH"]
    stock, candidate = (CpuinfoModule(path) for path in (a.stock, a.candidate))
    cases = 0
    for case in itertools.product((False, True), (0, 1, 0x8000000000000001, 0xffffffffffffffff),
                                  (0, -5), (0, -110), (False, True)):
        cached, value, attach_error, cpu_error, alloc_fail = case
        results = []
        for mod in (stock, candidate):
            mod.cached, mod.cpuinfo, mod.cpu_error = cached, value, cpu_error
            mod.alloc_fail = alloc_fail
            base = mod.scenario(1, 0, 7, cmd, attach_error)
            status = mod.read(mod.channel + LAYOUT["nx_layout_channel_cpuinfo_status"], 1)
            state = mod.read(mod.user + 0x274, 4)
            device = mod.read(mod.user + 0xd0, 8)
            results.append((base, status, state, device))
        if results[0] != results[1]:
            raise AssertionError((case, results))
        base, status, state, device = results[0]
        expected = attach_error or (-12 if alloc_fail else 0)
        assert base[0] == expected & 0xffffffff
        assert status == int(cached or cpu_error == 0)
        assert state == (0x55 if expected else 2)
        assert bool(device) == (expected == 0)
        names = [event[0] for event in base[4]]
        assert names.count("fastrpc_internal_invoke") == int(not cached)
        assert names.count("allocate_device") == int(attach_error == 0)
        cases += 1
    print(json.dumps({"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                      "cases": cases, "differences": 0, "layout": LAYOUT,
                      "limitations": ["Root attach and DSP invocation are modeled.",
                                      "No physical DSP is exercised."]}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
