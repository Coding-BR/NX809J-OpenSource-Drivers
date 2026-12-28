#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare selected zlog_test ARM64 behavior with mocked kernel services."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm

STUB, MEM, STACK, STOP = 0x5000000, 0x6000000, 0x6100000, 0x6200000
MASK = (1 << 64) - 1


class Module:
    def __init__(self, path):
        self.uc = uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        self.externals, self.names, self.symbols = {}, {}, {}
        for addr, size in ((STUB, 0x10000), (MEM, 0x10000),
                           (STACK, 0x4000), (STOP, 0x1000)):
            uc.mem_map(addr, size)
        with path.open("rb") as stream:
            elf = ELFFile(stream)
            assert elf["e_machine"] == "EM_AARCH64"
            tab = elf.get_section_by_name(".symtab")
            bases = {}
            for i, sec in enumerate(elf.iter_sections()):
                if sec["sh_flags"] & 2 and sec["sh_size"]:
                    assert sec["sh_size"] <= 0x10000
                    addr = 0x100000 + i * 0x10000
                    bases[i] = addr
                    uc.mem_map(addr, (sec["sh_size"] + 4095) & ~4095)
                    if sec["sh_type"] != "SHT_NOBITS":
                        uc.mem_write(addr, sec.data())

            def address(sym):
                idx = sym["st_shndx"]
                if idx == "SHN_UNDEF":
                    if sym.name not in self.externals:
                        addr = STUB + 16 * len(self.externals)
                        self.externals[sym.name] = addr
                        self.names[addr] = sym.name
                        uc.mem_write(addr, struct.pack("<I", 0xd65f03c0))
                    return self.externals[sym.name]
                return bases[idx] + sym["st_value"]

            for sym in tab.iter_symbols():
                idx = sym["st_shndx"]
                if sym.name and isinstance(idx, int) and idx in bases:
                    self.symbols[sym.name] = address(sym)
            for sec in elf.iter_sections():
                if sec["sh_type"] != "SHT_RELA" or sec["sh_info"] not in bases:
                    continue
                if elf.get_section(sec["sh_info"]).name not in (".text", ".init.text", ".exit.text", ".rodata", ".data", ".init.data", ".exit.data"):
                    continue
                for rel in sec.iter_relocations():
                    kind = rel["r_info_type"]
                    if not kind:
                        continue
                    pc = bases[sec["sh_info"]] + rel["r_offset"]
                    target = address(tab.get_symbol(rel["r_info_sym"])) + rel["r_addend"]
                    if kind == 257:
                        uc.mem_write(pc, struct.pack("<Q", target))
                        continue
                    word, = struct.unpack("<I", uc.mem_read(pc, 4))
                    if kind in (282, 283):
                        word = (word & ~0x3ffffff) | (((target - pc) >> 2) & 0x3ffffff)
                    elif kind == 275:
                        delta = (target >> 12) - (pc >> 12)
                        word = (word & ~0x60ffffe0) | ((delta & 3) << 29) | (((delta >> 2) & 0x7ffff) << 5)
                    elif kind == 277:
                        word = (word & ~0x003ffc00) | ((target & 4095) << 10)
                    elif kind in (278, 285, 286):
                        shift = {278: 0, 285: 2, 286: 3}[kind]
                        word = (word & ~0x003ffc00) | (((target & 4095) >> shift) << 10)
                    else:
                        raise ValueError(f"Unsupported relocation {kind}")
                    uc.mem_write(pc, struct.pack("<I", word))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, MEM + 0x8000)
        uc.hook_add(UC_HOOK_CODE, self.service, begin=STUB, end=STUB + 0x7fff)

    def x(self, n):
        return self.uc.reg_read(arm.UC_ARM64_REG_X0 + n)

    def put(self, addr, data):
        if data:
            self.uc.mem_write(addr, data)

    def string(self, addr):
        if not addr:
            return b""
        result = bytearray()
        for i in range(1024):
            c = self.uc.mem_read(addr + i, 1)[0]
            if not c:
                return bytes(result)
            result.append(c)
        raise AssertionError("Unterminated test string")

    def u64(self, addr, value):
        self.put(addr, struct.pack("<Q", value & MASK))

    def u32(self, addr, value):
        self.put(addr, struct.pack("<I", value & 0xffffffff))

    def byte(self, addr, value):
        self.put(addr, bytes([value]))

    def read(self, addr, size):
        return int.from_bytes(self.uc.mem_read(addr, size), "little")

    def invoke(self, name, *args):
        for i, value in enumerate(args):
            self.uc.reg_write(arm.UC_ARM64_REG_X0 + i, value & MASK)
        self.uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        self.uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
        self.uc.emu_start(self.symbols[name], STOP, count=30000)
        assert self.uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return self.x(0)

    def work_index(self, addr):
        if "works" in self.symbols:
            base = self.symbols["works"]
            if addr >= base and (addr - base) % 104 == 0 and (addr - base) // 104 < 5:
                return (addr - base) // 104
        for i in range(5):
            if self.symbols.get(f"zlog_test{i + 1}_work") == addr:
                return i
        raise AssertionError(f"Unknown delayed work {addr:#x}")

    def client_index(self, addr):
        if not addr:
            return None
        index = (addr - (MEM + 0x4000)) // 0x100
        assert 0 <= index < 5 and addr == MEM + 0x4000 + index * 0x100
        return index

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name == "_printk" or name == "init_timer_key":
            pass
        elif name == "alloc_workqueue":
            index = len(self.queue_ids)
            assert index < 5
            self.queue_ids[MEM + 0x3000 + index * 0x100] = index
            self.events.append((name, self.string(d).decode(), b & 0xffffffff, c & 0xffffffff))
            result = MEM + 0x3000 + index * 0x100
        elif name == "zte_misc_register_callback":
            node = self.string(self.read(a, 8)).decode()
            callbacks = tuple(self.read(a + off, 8) == self.symbols[key] for off, key in
                              ((8, "zlog_enable_test_set"), (16, "zlog_enable_test_get")))
            self.events.append((name, node, callbacks, bool(b)))
            result = -16 if self.fail_node else 0
        elif name == "sscanf":
            assert self.string(b) == b"%d"
            m = re.match(rb"\s*([+-]?\d+)", self.string(a))
            if m:
                self.u32(c, int(m.group(1)))
                result = 1
        elif name == "snprintf":
            assert self.string(c) == b"%d"
            data = str(self.x(3) & 0xffffffff).encode()
            self.put(a, data[:b - 1] + b"\0")
            result = len(data)
        elif name == "zlog_register_client":
            i = self.register_index
            self.register_index += 1
            assert i < 5
            fields = tuple(self.string(self.read(a + off, 8)).decode() for off in (8, 16, 24, 32))
            ops = self.read(a + 40, 8)
            callbacks = tuple(self.read(ops + off, 8) == self.symbols[key]
                              for off, key in ((0, "poll"), (8, "dump")))
            self.events.append((name, self.read(a, 4), fields, callbacks))
            result = 0 if self.fail_clients & (1 << i) else MEM + 0x4000 + i * 0x100
        elif name == "zlog_unregister_client":
            self.events.append((name, self.client_index(a)))
        elif name == "zlog_client_record":
            fmt = self.string(b)
            value = self.string(c) if fmt == b"%s" else fmt
            self.events.append((name, self.client_index(a), value.decode()))
            result = len(value)
        elif name == "zlog_client_notify":
            self.events.append((name, self.client_index(a), b & 0xffffffff))
        elif name == "get_random_u32":
            result = self.random
        elif name == "__msecs_to_jiffies":
            self.events.append((name, a & 0xffffffff))
            result = (a & 0xffffffff) // 10
        elif name == "queue_delayed_work_on":
            self.events.append((name, a & 0xffffffff, self.queue_ids[b], self.work_index(c), d))
            result = 1
        elif name in ("flush_delayed_work", "cancel_delayed_work_sync"):
            self.events.append((name, self.work_index(a)))
            result = 1
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def scenario(self, fail_clients, fail_node, random, commands):
        self.events, self.queue_ids = [], {}
        self.fail_clients, self.fail_node, self.random = fail_clients, fail_node, random
        self.register_index = 0
        # Reset the mutable state between independent runs.
        self.u32(self.symbols["zlog_enable_test_flag"], 0)
        results = [self.invoke("init_module") & 0xffffffff]
        for i in range(5):
            work = (self.symbols["works"] + i * 104 if "works" in self.symbols
                    else self.symbols[f"zlog_test{i + 1}_work"])
            assert self.read(work + 24, 8) == self.symbols[f"zlog_test{i + 1}_thread"]
        for command in commands:
            if isinstance(command, str) and command not in ("get", "poll", "dump"):
                self.register_index = 0
                self.put(MEM + 0x1000, command.encode() + b"\0")
                results.append(self.invoke("zlog_enable_test_set", MEM + 0x1000, 0) & 0xffffffff)
            elif command == "get":
                self.put(MEM + 0x1000, bytes(32))
                n = self.invoke("zlog_enable_test_get", MEM + 0x1000, 0)
                results.append((n, self.string(MEM + 0x1000).decode()))
            elif command == "poll":
                results.append(self.invoke("poll") & 0xffffffff)
            elif command == "dump":
                results.append(self.invoke("dump", MEM + 0x4000, 123) & 0xffffffff)
            elif isinstance(command, int):
                results.append(self.invoke(f"zlog_test{command}_thread", 0) & 0xffffffff)
            else:
                raise AssertionError(command)
        results.append(self.invoke("cleanup_module") & 0xffffffff)
        return results, self.events


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = Module(args.stock), Module(args.candidate)
    cases = 0
    differences = []
    sequences = [
        ["get", "bad", "0", "get", "1", "get", "1", 1, 2, 3, 4, 5, "poll", "dump", "0", "get"],
        ["-1", "2", "0", "0", "get", "poll", "dump"],
        ["1", "0", "1", 5, 1, "0"],
    ]
    for fail in range(32):
        for node in (False, True):
            for random in (0, 1, 4, 5, 0xffffffff):
                for sequence in sequences:
                    left = stock.scenario(fail, node, random, sequence)
                    right = candidate.scenario(fail, node, random, sequence)
                    cases += 1
                    if left != right:
                        if len(differences) < 5:
                            differences.append({"fail_clients": fail, "fail_node": node,
                                                "random": random, "sequence": sequence,
                                                "stock": left, "candidate": right})
    print(json.dumps({"stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                      "cases": cases, "differences": differences,
                      "limitations": ["Kernel services and workqueue execution are mocked",
                                      "Printk, timer internals, concurrency and hardware are not compared"]},
                     indent=2))
    if differences:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
