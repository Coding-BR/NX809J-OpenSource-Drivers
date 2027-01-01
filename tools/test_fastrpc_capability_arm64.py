#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare FastRPC capability queries with modeled DSP replies in ARM64."""
import argparse
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from test_fastrpc_ioctl_arm64 import IoctlModule, read_commands, verify_ioctl_layout, IOCTL_LAYOUT
from test_soc_fan_emulation import MEM, MASK, arm

CAP_LAYOUT = {
    "nx_layout_cap_domain": 0, "nx_layout_cap_attribute": 4,
    "nx_layout_cap_value": 8, "nx_layout_cap_size": 28,
    "nx_layout_inv_handle": 0, "nx_layout_inv_scalars": 4,
    "nx_layout_inv_args": 8, "nx_layout_arg_ptr": 0,
    "nx_layout_arg_length": 8, "nx_layout_arg_fd": 16, "nx_layout_arg_size": 24,
    "nx_layout_common_hmut": 56, "nx_layout_common_domains": 104,
    "nx_layout_common_domains_size": 2048, "nx_layout_domain_node": 0,
    "nx_layout_domain_id": 16,
}
ALLOC = MEM + 0x30000


def verify_cap_layout(path):
    verify_ioctl_layout(path)
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        table = elf.get_section_by_name(".symtab")
        for name, expected in CAP_LAYOUT.items():
            sym, = table.get_symbol_by_name(name)
            data = elf.get_section(sym["st_shndx"]).data()
            off = sym["st_value"]
            if int.from_bytes(data[off:off + 8], "little") != expected:
                raise ValueError("Unexpected layout: " + name)


class CapabilityModule(IoctlModule):
    def __init__(self, path):
        super().__init__(path)
        addr = self.symbols["fastrpc_internal_invoke"]
        self.internal[addr] = "fastrpc_internal_invoke"
        self.uc.hook_add(UC_HOOK_CODE, self.internal_service, begin=addr, end=addr)

    def internal_service(self, uc, pc, size, ctx):
        if self.internal[pc] != "fastrpc_internal_invoke":
            return super().internal_service(uc, pc, size, ctx)
        user, flags, invoke = (self.x(i) for i in range(3))
        assert user == self.user and flags == 1
        handle = self.read(invoke, 4)
        scalars = self.read(invoke + 4, 4)
        args = self.read(invoke + 8, 8)
        assert handle == 2 and scalars == 0x10100
        length_ptr = self.read(args, 8)
        output_ptr = self.read(args + 24, 8)
        assert self.read(length_ptr, 4) == 255
        assert self.read(args + 8, 8) == 4
        assert self.read(args + 16, 4) == 0xffffffff
        assert self.read(args + 32, 8) == 1020
        assert self.read(args + 40, 4) == 0xffffffff
        assert output_ptr == ALLOC + 4
        self.events.append(("dsp", handle, scalars, self.dsp_result))
        if self.dsp_result == 0:
            for i in range(1, 256):
                self.u32(output_ptr + (i - 1) * 4, 0xabc00000 + i)
        uc.reg_write(arm.UC_ARM64_REG_X0, self.dsp_result & MASK)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c = (self.x(i) for i in range(3))
        if name in ("mutex_lock", "mutex_unlock"):
            assert a == self.symbols["g_frpc"] + CAP_LAYOUT["nx_layout_common_hmut"]
            if name == "mutex_lock":
                assert not self.domain_locked
                self.domain_locked = True
            else:
                assert self.domain_locked
                self.domain_locked = False
            self.events.append((name,))
            result = 0
        elif name in ("__kmalloc_noprof", "__kmalloc", "kmalloc", "__kmalloc_cache_noprof"):
            self.events.append(("alloc", a))
            assert a == 1024 or name == "__kmalloc_cache_noprof"
            result = 0 if self.alloc_fail else ALLOC
            if result:
                self.put(ALLOC, bytes(1024))
        elif name == "kfree":
            assert a == ALLOC
            self.events.append(("free",))
            result = 0
        elif name == "memcpy":
            assert a == self.channel + IOCTL_LAYOUT["nx_layout_channel_attributes"]
            assert b == ALLOC and c == 1024
            self.put(a, bytes(uc.mem_read(b, c)))
            self.events.append(("cache", c))
            result = a
        elif name in ("_dev_info", "_dev_warn", "_dev_err", "_dev_dbg",
                      "__dynamic_dev_dbg", "kfree_sensitive"):
            self.events.append((name,))
            result = 0
        else:
            return super().service(uc, pc, size, ctx)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def query(self, command, domain, attribute, fault, alloc_fail, dsp_result, found):
        self.alloc_fail, self.dsp_result, self.domain_locked = alloc_fail, dsp_result, False
        table = self.symbols["g_frpc"] + CAP_LAYOUT["nx_layout_common_domains"]
        self.put(table, bytes(CAP_LAYOUT["nx_layout_common_domains_size"]))
        first, second = MEM + 0x22000, MEM + 0x22100
        self.put(first, bytes(0x200))
        if found:
            # Put a nonmatching entry before the requested domain in a later bucket.
            self.u64(table + 7 * 8, first)
            self.u64(first, second)
            self.u32(first + CAP_LAYOUT["nx_layout_domain_id"], (domain + 1) & 0xffffffff)
            self.u32(second + CAP_LAYOUT["nx_layout_domain_id"], domain)
        result = self.scenario(1, 0, 0, command, -5, (domain, attribute, False, fault))
        valid = self.read(self.channel + IOCTL_LAYOUT["nx_layout_channel_valid_attributes"], 1)
        attrs = bytes(self.uc.mem_read(self.channel + IOCTL_LAYOUT["nx_layout_channel_attributes"], 1024))
        assert not self.domain_locked
        return result, valid, attrs


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "layout"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    verify_cap_layout(a.layout)
    command = read_commands(a.layout)["GET_DSP_INFO"]
    stock, candidate = (CapabilityModule(path) for path in (a.stock, a.candidate))
    count = 0
    coverage = Counter()
    for domain, attribute, fault, alloc_fail, dsp_result, found in itertools.product(
        (0, 1, 4, 5, 0x100, 0xffffffff), (0, 1, 127, 255, 256, 0xffffffff),
        (None, "in", "out"), (False, True), (0, -5, 0x80000414), (False, True),
    ):
        case = (domain, attribute, fault, alloc_fail, dsp_result, found)
        old, new = stock.query(command, *case), candidate.query(command, *case)
        if old != new:
            raise AssertionError((case, old[0][:5], new[0][:5], old[1], new[1]))
        valid_domain = domain < 5 or found
        expected = (-14 if fault == "in" else -44 if not valid_domain else
                    -75 if attribute >= 256 else -12 if alloc_fail else
                    -95 if dsp_result == 0x80000414 else dsp_result if dsp_result else
                    -14 if fault == "out" else 0) & 0xffffffff
        assert old[0][0] == expected, (case, old[0][0], expected)
        queried = fault != "in" and valid_domain and attribute < 256 and not alloc_fail
        cached = queried and dsp_result == 0
        assert bool(old[1]) == cached, (case, old[1])
        if cached:
            values = struct.unpack("<256I", old[2])
            assert values == (0, *(0xabc00000 + i for i in range(1, 256)))
        events = [event[0] for event in old[0][4]]
        assert ("dsp" in events) == queried, (case, events)
        assert ("cache" in events) == cached, (case, events)
        assert ("free" in events) == queried, (case, events)
        count += 1
        coverage["dsp_queries"] += queried
        coverage["cache_populated"] += cached
        coverage["dynamic_domain_found"] += domain >= 5 and found and fault != "in"
        signed_result = old[0][0] if old[0][0] < 0x80000000 else old[0][0] - 0x100000000
        coverage["return_" + str(signed_result)] += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          cases=count, differences=0, coverage=dict(coverage), layout=CAP_LAYOUT,
                          limitations=["DSP invocation, allocation, locks and user copies are modeled.",
                                       "Domain table lookup is modeled. Physical discovery and DSP remain untested."]),
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
