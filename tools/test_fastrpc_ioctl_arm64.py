#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare scoped FastRPC ioctl paths with modeled kernel services in ARM64."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from test_soc_fan_emulation import Module, MEM, MASK, arm
from test_fastrpc_signal_arm64 import verify_layout

IOCTL_LAYOUT = {
    "nx_layout_file_private": 0x20,
    "nx_layout_user_refcount": 0x298,
    "nx_layout_channel_lock": 0xc990,
    "nx_layout_channel_teardown": 0xfa88,
    "nx_layout_channel_refcount": 0xc9d0,
    "nx_layout_channel_invoke_count": 0xfab4,
    "nx_layout_channel_wait_queue": 0xfad8,
    "nx_layout_channel_valid_attributes": 0xc9d4,
    "nx_layout_channel_attributes": 0xc9d8,
}


def verify_ioctl_layout(path):
    layout = verify_layout(path)
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        table = elf.get_section_by_name(".symtab")
        for name, expected in IOCTL_LAYOUT.items():
            sym, = table.get_symbol_by_name(name)
            data = elf.get_section(sym["st_shndx"]).data()
            start = sym["st_value"]
            actual = int.from_bytes(data[start:start + 8], "little")
            if actual != expected:
                raise ValueError((name, expected, actual))
            layout[name] = actual
    return layout


class IoctlModule(Module):
    def __init__(self, path):
        super().__init__(path, large_sections=True)
        self.uc.mem_map(MEM + 0x10000, 0x30000)
        self.internal = {}
        for name in ("fastrpc_channel_ctx_put", "fastrpc_file_put", "fastrpc_init_attach",
                     "_inline_copy_from_user", "_inline_copy_to_user"):
            addr = self.symbols[name]
            self.internal[addr] = name
            self.uc.hook_add(UC_HOOK_CODE, self.internal_service, begin=addr, end=addr)

    def internal_service(self, uc, pc, size, ctx):
        name = self.internal[pc]
        a, b = self.x(0), self.x(1)
        result = 0
        if name == "fastrpc_channel_ctx_put":
            assert a == self.channel
            off = a + IOCTL_LAYOUT["nx_layout_channel_refcount"]
            self.u32(off, self.read(off, 4) - 1)
            self.events.append((name,))
        elif name == "fastrpc_file_put":
            assert a == self.user and b == 0
            off = a + IOCTL_LAYOUT["nx_layout_user_refcount"]
            self.u32(off, self.read(off, 4) - 1)
            self.events.append((name, b))
        elif name in ("_inline_copy_from_user", "_inline_copy_to_user"):
            length = self.x(2)
            self.events.append((name, length))
            result = self.copy_user(name, a, b, length)
        elif name == "fastrpc_init_attach":
            assert a == self.user
            self.events.append((name, b & 0xffffffff))
            # Only failing attach paths are exercised, avoiding inlined creation.
            result = self.attach_error
        else:
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def copy_user(self, name, dest, src, length):
        direction = "in" if "from_user" in name else "out"
        if self.copy_fault == "all-in":
            assert direction == "in"
            return length
        assert length == 28
        if self.copy_fault == direction:
            return length
        self.put(dest, bytes(self.uc.mem_read(src, length)))
        return 0

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b = self.x(0), self.x(1)
        result = 0
        if name == "_raw_spin_lock_irqsave":
            assert a == self.channel + IOCTL_LAYOUT["nx_layout_channel_lock"]
            assert not self.locked
            self.locked = True
            result = 0x1234
        elif name == "_raw_spin_unlock_irqrestore":
            assert self.locked and b == 0x1234
            self.locked = False
        elif name in ("__arch_copy_from_user", "__arch_copy_to_user"):
            length = self.x(2)
            self.events.append((name, length))
            result = self.copy_user(name, a, b, length)
        elif name == "_dev_err":
            self.events.append((name, self.string(b)))
        elif name in ("__wake_up", "__wake_up_sync_key"):
            assert self.locked
            self.events.append((name, a == self.channel + IOCTL_LAYOUT["nx_layout_channel_wait_queue"], b))
        else:
            raise AssertionError("Unexpected kernel service " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def scenario(self, refcount, teardown, count, cmd, attach_error, info=None, dispatch_fault=False):
        self.events, self.locked, self.attach_error = [], False, attach_error
        self.copy_fault = "all-in" if dispatch_fault else None if info is None else info[3]
        file, self.user, self.channel = MEM + 0x1000, MEM + 0x2000, MEM + 0x10000
        self.put(file, bytes(0x1000))
        self.put(self.user, bytes(0x1000))
        self.put(self.channel, bytes(0x10000))
        self.u64(file + IOCTL_LAYOUT["nx_layout_file_private"], self.user)
        self.u64(self.user + 0x80, self.channel)
        self.u64(self.channel + 0xa8, MEM + 0x5000)
        self.u32(self.user + IOCTL_LAYOUT["nx_layout_user_refcount"], refcount)
        self.u32(self.channel + IOCTL_LAYOUT["nx_layout_channel_refcount"], 7)
        self.u32(self.channel + IOCTL_LAYOUT["nx_layout_channel_teardown"], teardown)
        self.u32(self.channel + IOCTL_LAYOUT["nx_layout_channel_invoke_count"], count)
        arg = MEM + 0x6000
        if info is not None:
            domain, attribute, cached, _ = info
            self.put(arg, bytes(28))
            self.u32(arg, domain)
            self.u32(arg + 4, attribute)
            self.u32(arg + 8, 0xdeadbeef)
            self.byte(self.channel + IOCTL_LAYOUT["nx_layout_channel_valid_attributes"], int(cached))
            for i in range(256):
                self.u32(self.channel + IOCTL_LAYOUT["nx_layout_channel_attributes"] + 4 * i, 0xabc00000 + i)
        result = self.invoke("fastrpc_device_ioctl", file, cmd, arg) & 0xffffffff
        assert not self.locked
        return (result, self.read(self.user + IOCTL_LAYOUT["nx_layout_user_refcount"], 4),
                self.read(self.channel + IOCTL_LAYOUT["nx_layout_channel_refcount"], 4),
                self.read(self.channel + IOCTL_LAYOUT["nx_layout_channel_invoke_count"], 4),
                self.events, bytes(self.uc.mem_read(arg, 28)) if info is not None else b"")


def read_commands(path):
    commands = {}
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        table = elf.get_section_by_name(".symtab")
        for sym in table.iter_symbols():
            if sym.name.startswith("nx_ioctl_"):
                data = elf.get_section(sym["st_shndx"]).data()
                offset = sym["st_value"]
                commands[sym.name[9:]] = int.from_bytes(data[offset:offset + 8], "little")
    if len(commands) != 13 or len(set(commands.values())) != 13:
        raise ValueError("Unexpected ioctl command definitions")
    return commands


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "layout"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    layout = verify_ioctl_layout(a.layout)
    stock, candidate = (IoctlModule(path) for path in (a.stock, a.candidate))
    cases = 0
    observed = set()
    # Unknown commands, teardown, dead user and failing SNS attach.
    for case in itertools.product((0, 1, 2, 17), (0, 1, 0xffffffff), (0, 1, 2, 7, 0xffffffff),
                                  (0, 0xffffffff, 0x12345678, 0x5208), (-5, -12)):
        old, new = stock.scenario(*case), candidate.scenario(*case)
        if old != new:
            raise AssertionError((case, old, new))
        refcount, teardown, count, cmd, error = case
        expected = (-2 if refcount == 0 else -32 if teardown else
                    error if cmd == 0x5208 else -25) & 0xffffffff
        assert old[:4] == (expected, refcount, 7, count), (case, old)
        names = [event[0] for event in old[4]]
        if refcount == 0:
            assert names == ["_dev_err"], (case, names)
        else:
            assert names[-2:] == ["fastrpc_channel_ctx_put", "fastrpc_file_put"], (case, names)
            if not teardown and cmd == 0x5208:
                assert "fastrpc_init_attach" in names, (case, names)
            if not teardown and count == 0:
                assert any(name.startswith("__wake_up") for name in names), (case, names)
        observed.update(names)
        cases += 1
    info_cases = 0
    for info in itertools.product((0, 1, 4), (0, 1, 127, 255, 256, 0xffffffff), (True,),
                                  (None, "in", "out")):
        args = (1, 0, 0, 0xc01c520d, -5, info)
        old, new = stock.scenario(*args), candidate.scenario(*args)
        if old != new:
            raise AssertionError((info, old, new))
        domain, attribute, _, fault = info
        expected = (-14 if fault == "in" else
                    -75 if attribute >= 256 else
                    -14 if fault == "out" else 0) & 0xffffffff
        assert old[:4] == (expected, 1, 7, 0), (info, old)
        names = [event[0] for event in old[4]]
        assert any("copy_from_user" in name for name in names)
        if expected == 0:
            assert int.from_bytes(old[5][8:12], "little") == 0xabc00000 + attribute
            assert any("copy_to_user" in name for name in names)
        observed.update(names)
        info_cases += 1
    commands = read_commands(a.layout)
    # Only paths that fail before a DSP request are included.
    dispatch_errors = {"ALLOC_DMA_BUFF": -14, "FREE_DMA_BUFF": -25, "INIT_CREATE": -14,
                       "INIT_CREATE_STATIC": -13, "INVOKE": -14, "MEM_MAP": -112,
                       "MEM_UNMAP": -112, "MMAP": -112, "MUNMAP": -112,
                       "MULTIMODE_INVOKE": -14}
    dispatch_cases = 0
    for name, count in itertools.product(dispatch_errors, (0, 1, 7, 0xffffffff)):
        args = (1, 0, count, commands[name], -5)
        old, new = stock.scenario(*args, dispatch_fault=True), candidate.scenario(*args, dispatch_fault=True)
        if old != new:
            raise AssertionError((name, count, old, new))
        assert old[:4] == (dispatch_errors[name] & 0xffffffff, 1, 7, count), (name, old)
        observed.update(event[0] for event in old[4])
        dispatch_cases += 1
    print(json.dumps({"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                      "cases": cases, "cached_info_cases": info_cases, "dispatch_error_cases": dispatch_cases,
                      "commands": commands, "differences": 0, "layout": layout, "observed_services": sorted(observed),
                      "limitations": ["Covers unknown commands, teardown, dead users, failing SNS attach, cached legacy-domain queries and selected early dispatch failures.",
                                      "Reference releases, locking, attach, user copies and wakeups are modeled. Uncached DSP queries, other successful dispatch and hardware are untested."]},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
