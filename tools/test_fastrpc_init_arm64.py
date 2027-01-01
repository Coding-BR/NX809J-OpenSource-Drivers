#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare FastRPC module initialization and domain shutdown in ARM64."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from test_fastrpc_session_arm64 import verify_layout as verify_prior_layout
from test_soc_fan_emulation import Module, MEM, MASK, arm

LAYOUT = {"nx_layout_common_dsp_counter": 0x868, "nx_layout_common_idr": 0x878,
          "nx_layout_common_debugfs": 0x898, "nx_layout_dsp_count": 4}
ROOT = MEM + 0x9000
DOMAINS = MEM + 0x10000


def verify_layout(path):
    verify_prior_layout(path)
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        table = elf.get_section_by_name(".symtab")
        for name, expected in LAYOUT.items():
            sym, = table.get_symbol_by_name(name)
            data = elf.get_section(sym["st_shndx"]).data()
            pos = sym["st_value"]
            if int.from_bytes(data[pos:pos + 8], "little") != expected:
                raise ValueError("Unexpected layout: " + name)


class InitModule(Module):
    def __init__(self, path):
        super().__init__(path, large_sections=True)
        self.uc.mem_map(DOMAINS, 0x10000)
        self.hooks = {}
        for name in ("fastrpc_sysfs_register_kset", "fastrpc_sysfs_deregister_kset",
                     "fastrpc_transport_init", "fastrpc_transport_deinit", "fastrpc_sysfs_domain_remove"):
            addr = self.symbols[name]
            self.hooks[addr] = name
            self.uc.hook_add(UC_HOOK_CODE, self.internal, begin=addr, end=addr)

    def internal(self, uc, pc, size, ctx):
        name = self.hooks[pc]
        if name == "fastrpc_sysfs_domain_remove":
            domain = self.x(0)
            self.events.append((name, self.domain_addresses[domain]))
        else:
            self.events.append((name,))
        result = self.sysfs if name == "fastrpc_sysfs_register_kset" else (
            self.transport if name == "fastrpc_transport_init" else 0)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def service(self, uc, pc, size, ctx):
        name, a, b, c = self.names[pc], self.x(0), self.x(1), self.x(2)
        common = self.symbols["g_frpc"]
        result = 0
        if name == "__mutex_init":
            assert a in (common + 8, common + 56)
            self.events.append((name, a - common, self.string(b)))
        elif name == "memset":
            assert common <= a and a + c <= common + 0x8a0 and b == 0
            self.put(a, bytes(c))
            self.events.append((name, a - common, c))
            result = a
        elif name == "__platform_driver_register":
            assert a == self.symbols["fastrpc_cb_driver"] and b == self.symbols["__this_module"]
            self.events.append((name,))
            result = self.platform
        elif name == "platform_driver_unregister":
            assert a == self.symbols["fastrpc_cb_driver"]
            self.events.append((name,))
        elif name == "debugfs_create_dir":
            assert self.string(a) == b"fastrpc" and b == 0
            self.events.append((name,))
            result = self.debugfs
        elif name in ("debugfs_remove_recursive", "debugfs_remove"):
            self.events.append((name, a))
        elif name == "kfree":
            self.events.append((name, self.domain_addresses[a]))
        elif name == "idr_destroy":
            assert a == common + LAYOUT["nx_layout_common_idr"]
            self.events.append((name,))
        elif name in ("mutex_lock", "mutex_unlock"):
            assert a == common + 56
            self.events.append((name,))
        elif name == "_printk":
            self.events.append((name, self.string(a)))
        else:
            raise AssertionError("Unexpected kernel service " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def scenario(self, sysfs, platform, transport, debugfs, buckets=()):
        self.sysfs, self.platform, self.transport, self.debugfs = sysfs, platform, transport, debugfs
        self.events = []
        self.domain_addresses = {}
        common = self.symbols["g_frpc"]
        self.put(common, bytes(0x8a0))
        self.put(common + 104, bytes([0xaa]) * 2048)
        result = self.invoke("init_module") & 0xffffffff
        init_events = tuple(self.events)
        counters = tuple(self.read(common + 0x868 + i * 4, 4) for i in range(4))
        table = bytes(self.uc.mem_read(common + 104, 2048))
        root = self.read(common + 0x898, 8)
        exit_events = ()
        remaining = ()
        if result == 0:
            self.events = []
            self.put(DOMAINS, bytes(0x10000))
            tails = {}
            for index, bucket in enumerate(buckets):
                assert 0 <= bucket < 256
                node = DOMAINS + index * 0x100
                self.domain_addresses[node] = index
                head = common + 104 + bucket * 8
                link = tails.get(bucket, head)
                self.u64(link, node)
                self.u64(node + 8, link)
                tails[bucket] = node
            self.invoke("cleanup_module")
            chains = []
            for bucket in range(256):
                node = self.read(common + 104 + bucket * 8, 8)
                chain = []
                while node:
                    index = self.domain_addresses[node]
                    assert index not in chain
                    chain.append(index)
                    node = self.read(node, 8)
                if chain:
                    chains.append((bucket, tuple(chain)))
            remaining = tuple(chains)
            exit_events = tuple(self.events)
        return result, counters, table, root, init_events, exit_events, remaining


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "layout"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    verify_layout(args.layout)
    stock, candidate = (InitModule(p) for p in (args.stock, args.candidate))
    cases = 0
    for case in itertools.product((0, -12), (0, 1, -5), (0, 1, -19),
                                  (0, ROOT, MASK - 1), ((), (0,), (255, 0, 255), (1, 1, 1, 1))):
        old, new = stock.scenario(*case), candidate.scenario(*case)
        if old != new:
            raise AssertionError((case, old[:2], new[:2], old[3:], new[3:]))
        sysfs, platform, transport, debugfs, buckets = case
        expected = platform if platform < 0 else transport if transport < 0 else 0
        assert old[0] == expected & 0xffffffff
        assert old[1] == (0xffffffff,) * 4 and old[2] == bytes(2048)
        assert old[3] == (debugfs if expected == 0 and debugfs == ROOT else 0)
        if expected == 0:
            removed = [e[1] for e in old[5] if e[0] == "fastrpc_sysfs_domain_remove"]
            freed = [e[1] for e in old[5] if e[0] == "kfree"]
            order = sorted(range(len(buckets)), key=lambda i: (buckets[i], i))
            assert removed == freed and all(i in order for i in removed)
            assert len(removed) == len(set(removed))
            assert len(removed) + sum(len(chain) for _, chain in old[6]) == len(buckets)
        cases += 1
    collision = stock.scenario(0, 0, 0, ROOT, (1, 1, 1, 1))
    other = candidate.scenario(0, 0, 0, ROOT, (1, 1, 1, 1))
    assert collision == other
    collision_example = {
        "bucket": 1,
        "inserted": 4,
        "removed": [e[1] for e in collision[5] if e[0] == "fastrpc_sysfs_domain_remove"],
        "remaining_chains": collision[6],
        "scope": "Modeled kernel free; physical allocator and concurrent teardown are not tested.",
    }
    print(json.dumps({"stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                      "cases": cases, "differences": 0, "layout": LAYOUT, "collision_example": collision_example,
                      "limitations": ["Kernel registration, transport, debugfs and mutexes are modeled.",
                                      "Shutdown covers empty, distinct and colliding domain buckets.",
                                      "No physical device or concurrent teardown is exercised."]},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
