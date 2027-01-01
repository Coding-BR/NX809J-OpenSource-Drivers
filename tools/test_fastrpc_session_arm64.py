#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare FastRPC session selection and reference counts in ARM64."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile
from test_fastrpc_cpuinfo_arm64 import verify_layout as verify_prior_layout
from test_soc_fan_emulation import Module, MEM, MASK, arm

LAYOUT = {
    "nx_layout_channel_devptr": 0xa8, "nx_layout_channel_sessions": 0xb0,
    "nx_layout_channel_sesscount": 4, "nx_layout_channel_pd_type": 0xfa84,
    "nx_layout_user_sharedcb": 0x134, "nx_layout_pool_size": 0x400,
    "nx_layout_pool_pd": 0x3f0, "nx_layout_pool_secure": 0x3f4,
    "nx_layout_pool_shared": 0x3f5, "nx_layout_pool_count": 0x3f8,
    "nx_layout_pool_usecount": 0x3fc, "nx_layout_pool_valid": 0xc,
    "nx_layout_common_trusted": 0x890, "nx_layout_max_sessions": 50,
    "nx_layout_pd_default": 0, "nx_layout_pd_cpz": 6, "nx_layout_pd_ext": 10,
}
USER, CHANNEL = MEM + 0x1000, MEM + 0x10000
BASE = CHANNEL + LAYOUT["nx_layout_channel_sessions"]
# pd type, secure, shared, valid, SMMU count, use count
PROFILES = ((0, 0, 0, 0, 0, 0), (1, 0, 0, 1, 1, 0),
            (3, 0, 1, 1, 1, 0), (7, 0, 0, 1, 1, 1),
            (9, 0, 0, 1, 2, 2), (6, 1, 1, 1, 1, 0),
            (0, 1, 0, 1, 1, 0), (10, 0, 1, 1, 2, 1))


def verify_layout(path):
    verify_prior_layout(path)
    with path.open("rb") as f:
        elf = ELFFile(f)
        table = elf.get_section_by_name(".symtab")
        for name, expected in LAYOUT.items():
            sym, = table.get_symbol_by_name(name)
            data = elf.get_section(sym["st_shndx"]).data()
            pos = sym["st_value"]
            if int.from_bytes(data[pos:pos + 8], "little") != expected:
                raise ValueError("Unexpected layout: " + name)


class SessionModule(Module):
    def __init__(self, path):
        super().__init__(path, large_sections=True)
        self.uc.mem_map(MEM + 0x10000, 0x30000)

    def service(self, uc, pc, size, ctx):
        name, a, b = self.names[pc], self.x(0), self.x(1)
        assert a == CHANNEL + 0xc990
        if name == "_raw_spin_lock_irqsave":
            assert not self.locked
            self.locked = True
            self.events.append("lock")
            result = 0x1234
        elif name == "_raw_spin_unlock_irqrestore":
            assert self.locked and b == 0x1234
            self.locked = False
            self.events.append("unlock")
            result = 0
        else:
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def scenario(self, dev, trusted, secure, shared, configured, existing, pd, count, profiles):
        self.locked, self.events = False, []
        self.put(USER, bytes(0x1000))
        self.put(CHANNEL, bytes(0x10000))
        self.byte(self.symbols["g_frpc"] + LAYOUT["nx_layout_common_trusted"], int(trusted))
        self.u64(USER + 0x80, CHANNEL)
        self.u64(USER + 0x88, BASE if existing else 0)
        self.byte(USER + LAYOUT["nx_layout_user_sharedcb"], int(shared))
        self.u64(CHANNEL + LAYOUT["nx_layout_channel_devptr"], MEM + 0x6000 if dev else 0)
        self.u32(CHANNEL + LAYOUT["nx_layout_channel_sesscount"], count)
        self.u32(CHANNEL + LAYOUT["nx_layout_channel_pd_type"], configured)
        for i, (p, sec, sh, valid, total, used) in enumerate(profiles):
            addr = BASE + i * LAYOUT["nx_layout_pool_size"]
            self.u32(addr + LAYOUT["nx_layout_pool_pd"], p)
            self.byte(addr + LAYOUT["nx_layout_pool_secure"], sec)
            self.byte(addr + LAYOUT["nx_layout_pool_shared"], sh)
            self.byte(addr + LAYOUT["nx_layout_pool_valid"], valid)
            self.u32(addr + LAYOUT["nx_layout_pool_count"], total)
            self.u32(addr + LAYOUT["nx_layout_pool_usecount"], used)
        result = self.invoke("fastrpc_session_alloc", USER, int(secure), pd)
        assert not self.locked
        uses = tuple(self.read(BASE + i * LAYOUT["nx_layout_pool_size"] +
                               LAYOUT["nx_layout_pool_usecount"], 4) for i in range(len(profiles)))
        return result, uses, self.events


def expected(dev, trusted, secure, shared, configured, existing, pd, count, profiles):
    uses = [p[5] for p in profiles]
    if not dev:
        return 0, tuple(uses), []
    if trusted and pd == 1:
        pd = 9
    if secure and configured:
        pd, shared = 6, True
    elif secure:
        pd = 0
    if existing and not secure and profiles[0][0] == pd:
        return BASE, tuple(uses), []
    selected = 0
    for i, (p, sec, sh, valid, total, used) in enumerate(profiles[:max(0, count)]):
        if p == 10 and sh:
            shared = True
        if ((used == 0 or total > 1) and valid and bool(sec) == bool(secure) and
                bool(sh) == bool(shared) and (pd == 0 or p == pd or secure)):
            selected = BASE + i * LAYOUT["nx_layout_pool_size"]
            uses[i] += 1
            break
    return selected, tuple(uses), ["lock", "unlock"]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "layout"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    verify_layout(a.layout)
    stock, candidate = (SessionModule(path) for path in (a.stock, a.candidate))
    cases = 0
    for flags in itertools.product((False, True), repeat=6):
        dev, trusted, secure, shared, configured, existing = flags
        for pd, profiles in itertools.product((0, 1, 3, 6, 7, 9, 10), itertools.product(PROFILES, repeat=2)):
            case = (dev, trusted, secure, shared, int(configured), existing, pd, 2, profiles)
            old, new = stock.scenario(*case), candidate.scenario(*case)
            want = expected(*case)
            if old != new or old != want:
                raise AssertionError((case, old, new, want))
            cases += 1
    for count, profiles in itertools.product((-1, 0, 1, 2), itertools.product(PROFILES, repeat=2)):
        case = (True, False, False, False, 0, False, 3, count, profiles)
        old, new, want = stock.scenario(*case), candidate.scenario(*case), expected(*case)
        if old != new or old != want:
            raise AssertionError((case, old, new, want))
        cases += 1
    for count, target, pd in itertools.product((0, 1, 49, 50), (0, 24, 48, 49), (1, 3, 7)):
        profiles = [PROFILES[0]] * LAYOUT["nx_layout_max_sessions"]
        profiles[target] = (pd, 0, 0, 1, 1, 0)
        case = (True, False, False, False, 1, False, pd, count, profiles)
        old, new, want = stock.scenario(*case), candidate.scenario(*case), expected(*case)
        if old != new or old != want:
            raise AssertionError((count, target, pd, old, new, want))
        cases += 1
    print(json.dumps({"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                      "cases": cases, "differences": 0, "layout": LAYOUT,
                      "limitations": ["Modeled session pools and lock services; no real SMMU or concurrency.",
                                      "Trusted-VM state is modeled in the global context."]},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
