#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare FastRPC attach and sensor-PD lookup with modeled DSP services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from test_fastrpc_create_arm64 import verify_create_layout
from test_soc_fan_emulation import Module, MEM, MASK, arm

LAYOUT = {
    "nx_layout_user_secure": 0x130, "nx_layout_user_sctx": 0x88,
    "nx_layout_user_spd": 0xb8, "nx_layout_user_servloc": 0x138,
    "nx_layout_channel_spd": 0xc8b0, "nx_layout_spd_size": 0x38,
    "nx_layout_spd_name": 0, "nx_layout_spd_up": 0x28,
    "nx_layout_domain_type": 0x3c, "nx_layout_spd_count": 4,
    "nx_layout_type_lpass": 2, "nx_layout_type_sdsp": 3,
    "nx_layout_msg_zero_pid": 1, "nx_layout_init_handle": 1,
    "nx_layout_init_attach_scalar": 0x10000,
}
USER, CHANNEL, DOMAIN = MEM + 0x1000, MEM + 0x10000, MEM + 0x22000
TEXT, POOL = MEM + 0x24000, MEM + 0x25000


def verify_attach_layout(path):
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


class AttachModule(Module):
    def __init__(self, path):
        super().__init__(path, large_sections=True)
        self.uc.mem_map(MEM + 0x10000, 0x30000)
        self.hooks = {}
        for name in ("fastrpc_session_alloc", "fastrpc_internal_invoke",
                     "fastrpc_create_session_debugfs"):
            addr = self.symbols[name]
            self.hooks[addr] = name
            self.uc.hook_add(UC_HOOK_CODE, self.internal, begin=addr, end=addr)

    def internal(self, uc, pc, size, ctx):
        name = self.hooks[pc]
        a, b, c = (self.x(i) for i in range(3))
        assert a == USER
        if name == "fastrpc_session_alloc":
            self.events.append((name, b, c & 0xffffffff))
            result = POOL if self.session else 0
        elif name == "fastrpc_internal_invoke":
            assert b == LAYOUT["nx_layout_msg_zero_pid"]
            handle, scalar, args = self.read(c, 4), self.read(c + 4, 4), self.read(c + 8, 8)
            assert (handle, scalar) == (1, 0x10000)
            ptr = self.read(args, 8)
            assert self.read(args + 8, 8) == 4 and self.read(args + 16, 4) == 0xffffffff
            self.events.append((name, b, handle, scalar, self.read(ptr, 4)))
            result = self.invoke_result
        else:
            self.events.append((name,))
            result = 0
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b = self.x(0), self.x(1)
        if name == "strcmp":
            left, right = self.string(a), self.string(b)
            result = (left > right) - (left < right)
            self.events.append((name, left, right))
        elif name == "_dev_err":
            self.events.append((name, self.string(b)))
            result = 0
        else:
            raise AssertionError("Unexpected kernel service " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def scenario(self, secure, session, pd, configured, domain_type, index, up, invoke_result):
        self.events, self.session, self.invoke_result = [], session, invoke_result
        self.put(USER, bytes(0x1000))
        self.put(CHANNEL, bytes(0x10000))
        self.put(DOMAIN, bytes(0x1000))
        self.put(TEXT, b"sensors_pdr_adsp\0sensors_pdr_slpi\0other_service\0")
        self.u64(USER + 0x80, CHANNEL)
        self.u64(CHANNEL + 0x18, DOMAIN)
        self.byte(USER + LAYOUT["nx_layout_user_secure"], int(secure))
        self.u32(USER + 0xf4, 0x12345678)
        self.u32(USER + 0x10c, configured)
        self.u32(DOMAIN + LAYOUT["nx_layout_domain_type"], domain_type)
        # Supply a valid prior service name for unsupported domain types.
        self.u64(USER + LAYOUT["nx_layout_user_servloc"], TEXT)
        for i in range(LAYOUT["nx_layout_spd_count"]):
            self.u64(CHANNEL + LAYOUT["nx_layout_channel_spd"] + i * LAYOUT["nx_layout_spd_size"], TEXT + 34)
        if index >= 0:
            spd = CHANNEL + LAYOUT["nx_layout_channel_spd"] + index * LAYOUT["nx_layout_spd_size"]
            self.u64(spd, TEXT + (17 if domain_type == 3 else 0))
            self.u32(spd + LAYOUT["nx_layout_spd_up"], int(up))
        ret = self.invoke("fastrpc_init_attach", USER, pd) & 0xffffffff
        loc = self.read(USER + LAYOUT["nx_layout_user_servloc"], 8)
        return (ret, self.read(USER + 0x10c, 4), self.read(USER + 0x88, 8),
                self.read(USER + 0xb8, 8), self.string(loc), self.events)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "layout"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    verify_attach_layout(a.layout)
    stock, candidate = (AttachModule(path) for path in (a.stock, a.candidate))
    cases = 0
    for case in itertools.product((False, True), (False, True), (1, 3), (0, 7),
                                  (0, 1, 2, 3, 4), (-1, 0, 1, 2, 3), (False, True), (0, -5)):
        old, new = stock.scenario(*case), candidate.scenario(*case)
        if old != new:
            raise AssertionError((case, old, new))
        secure, session, pd, configured, domain_type, index, up, invoke_result = case
        result, actual_pd, sctx, spd, location, events = old
        expected = (-13 if not secure else -16 if not session else
                    -87 if pd == 3 and index < 0 else
                    -107 if pd == 3 and not up else invoke_result)
        assert result == expected & 0xffffffff, (case, old)
        allocated = secure and session
        assert actual_pd == ((configured or pd) if allocated else configured)
        assert sctx == (POOL if allocated else 0)
        linked = allocated and pd == 3 and index >= 0 and up
        assert spd == (CHANNEL + LAYOUT["nx_layout_channel_spd"] +
                       index * LAYOUT["nx_layout_spd_size"] if linked else 0)
        names = [event[0] for event in events]
        if secure:
            assert events[0] == ("fastrpc_session_alloc", 0, configured)
        if allocated and pd == 3:
            assert names.count("strcmp") == (index + 1 if index >= 0 else 4)
        assert names.count("fastrpc_internal_invoke") == int(allocated and (pd != 3 or linked))
        assert names.count("fastrpc_create_session_debugfs") == int(expected == 0)
        cases += 1
    print(json.dumps({"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                      "cases": cases, "differences": 0, "layout": LAYOUT,
                      "limitations": ["Session allocation, DSP invocation and debugfs are modeled.",
                                      "No physical DSP or concurrent PDR events are exercised."]},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
