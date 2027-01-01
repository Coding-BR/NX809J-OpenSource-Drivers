#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare FastRPC attach with native session allocation and sensor lookup."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from unicorn import UC_HOOK_CODE
from test_fastrpc_attach_arm64 import (USER, CHANNEL, DOMAIN, TEXT, LAYOUT as ATTACH,
                                      verify_attach_layout)
from test_fastrpc_session_arm64 import (SessionModule, LAYOUT as SESSION, BASE,
                                       PROFILES, expected, verify_layout)
from test_soc_fan_emulation import MEM, MASK, arm


class IntegratedModule(SessionModule):
    def __init__(self, path):
        super().__init__(path)
        self.hooks = {}
        for name in ("fastrpc_internal_invoke", "fastrpc_create_session_debugfs"):
            addr = self.symbols[name]
            self.hooks[addr] = name
            self.uc.hook_add(UC_HOOK_CODE, self.internal, begin=addr, end=addr)

    def internal(self, uc, pc, size, ctx):
        name = self.hooks[pc]
        a, b, c = (self.x(i) for i in range(3))
        assert a == USER
        if name == "fastrpc_internal_invoke":
            assert b == 1
            handle, scalar, args = self.read(c, 4), self.read(c + 4, 4), self.read(c + 8, 8)
            ptr = self.read(args, 8)
            assert (handle, scalar, self.read(args + 8, 8), self.read(args + 16, 4)) == (1, 0x10000, 4, 0xffffffff)
            self.events.append((name, self.read(ptr, 4)))
            result = self.invoke_result
        else:
            self.events.append((name,))
            result = 0
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def service(self, uc, pc, size, ctx):
        name, a, b = self.names[pc], self.x(0), self.x(1)
        if name == "strcmp":
            left, right = self.string(a), self.string(b)
            self.events.append((name, left, right))
            result = (left > right) - (left < right)
        elif name == "_dev_err":
            self.events.append((name, self.string(b)))
            result = 0
        else:
            return super().service(uc, pc, size, ctx)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def scenario(self, secure, dev, trusted, shared, configured, pd, domain, index, up, reply, profiles):
        self.events, self.locked, self.invoke_result = [], False, reply
        self.put(USER, bytes(0x1000))
        self.put(CHANNEL, bytes(0x10000))
        self.put(DOMAIN, bytes(0x1000))
        self.put(TEXT, b"sensors_pdr_adsp\0sensors_pdr_slpi\0other_service\0")
        self.byte(self.symbols["g_frpc"] + SESSION["nx_layout_common_trusted"], int(trusted))
        self.u64(USER + 0x80, CHANNEL)
        self.u64(CHANNEL + 0x18, DOMAIN)
        self.u64(CHANNEL + SESSION["nx_layout_channel_devptr"], MEM + 0x6000 if dev else 0)
        self.u32(CHANNEL + SESSION["nx_layout_channel_sesscount"], len(profiles))
        self.u32(CHANNEL + SESSION["nx_layout_channel_pd_type"], 1)
        self.byte(USER + ATTACH["nx_layout_user_secure"], int(secure))
        self.byte(USER + SESSION["nx_layout_user_sharedcb"], int(shared))
        self.u32(USER + 0xf4, 0x12345678)
        self.u32(USER + 0x10c, configured)
        self.u32(DOMAIN + ATTACH["nx_layout_domain_type"], domain)
        self.u64(USER + ATTACH["nx_layout_user_servloc"], TEXT)
        for i, (p, sec, sh, valid, total, used) in enumerate(profiles):
            addr = BASE + i * SESSION["nx_layout_pool_size"]
            self.u32(addr + SESSION["nx_layout_pool_pd"], p)
            self.byte(addr + SESSION["nx_layout_pool_secure"], sec)
            self.byte(addr + SESSION["nx_layout_pool_shared"], sh)
            self.byte(addr + SESSION["nx_layout_pool_valid"], valid)
            self.u32(addr + SESSION["nx_layout_pool_count"], total)
            self.u32(addr + SESSION["nx_layout_pool_usecount"], used)
        for i in range(4):
            self.u64(CHANNEL + ATTACH["nx_layout_channel_spd"] + i * ATTACH["nx_layout_spd_size"], TEXT + 34)
        if index >= 0:
            addr = CHANNEL + ATTACH["nx_layout_channel_spd"] + index * ATTACH["nx_layout_spd_size"]
            self.u64(addr, TEXT + (17 if domain == 3 else 0))
            self.u32(addr + ATTACH["nx_layout_spd_up"], int(up))
        result = self.invoke("fastrpc_init_attach", USER, pd) & 0xffffffff
        assert not self.locked
        uses = tuple(self.read(BASE + i * SESSION["nx_layout_pool_size"] +
                               SESSION["nx_layout_pool_usecount"], 4) for i in range(len(profiles)))
        return (result, self.read(USER + 0x10c, 4), self.read(USER + 0x88, 8),
                self.read(USER + 0xb8, 8), self.string(self.read(USER + 0x138, 8)), uses, self.events)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "layout"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    verify_layout(a.layout)
    verify_attach_layout(a.layout)
    stock, candidate = (IntegratedModule(path) for path in (a.stock, a.candidate))
    pairs = ((0, 1), (1, 2), (2, 4), (3, 4), (7, 1), (5, 6))
    cases = 0
    for secure, dev, trusted, shared, configured, pd, domain, index, up, reply, pair in itertools.product(
            (False, True), (False, True), (False, True), (False, True), (0, 1, 7), (1, 3),
            (1, 2, 3), (-1, 0, 3), (False, True), (0, -5), pairs):
        profiles = tuple(PROFILES[i] for i in pair)
        case = secure, dev, trusted, shared, configured, pd, domain, index, up, reply, profiles
        old, new = stock.scenario(*case), candidate.scenario(*case)
        if old != new:
            raise AssertionError((case, old, new))
        selected, uses, _ = expected(dev, trusted, False, shared, 1, False, configured, 2, profiles)
        if not secure:
            selected, uses = 0, tuple(p[5] for p in profiles)
        result = (-13 if not secure else -16 if not selected else
                  -87 if pd == 3 and index < 0 else -107 if pd == 3 and not up else reply)
        assert old[0] == result & 0xffffffff and old[2] == selected and old[5] == uses, (case, old)
        assert old[1] == ((configured or pd) if selected else configured)
        cases += 1
    print(json.dumps({"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                      "cases": cases, "differences": 0,
                      "limitations": ["Attach, session allocation and sensor lookup execute ARM64 code.",
                                      "Locks, string comparison, DSP invocation and debugfs are modeled.",
                                      "No real SMMU, DSP, concurrency or hardware is exercised."]},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
