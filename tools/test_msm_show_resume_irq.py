#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare ARM64 freeze-hook and GIC decisions with mocked kernel services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn import arm64_const as arm

STUB, MEM, STACK, STOP = 0x5000000, 0x6000000, 0x6100000, 0x6200000
MASK = (1 << 64) - 1
HOOKS = ("signal_catch_for_freeze", "binder_catch_for_freeze_notify",
         "binder_trans_for_freeze_notify")


class Module:
    def __init__(self, path, candidate):
        self.uc = uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        self.events = []
        self.stubs = {}
        self.fn = {}
        for addr, size in ((STUB, 0x10000), (MEM, 0x10000),
                           (STACK, 0x4000), (STOP, 0x1000)):
            uc.mem_map(addr, size)
        with path.open("rb") as stream:
            elf = ELFFile(stream)
            assert elf["e_machine"] == "EM_AARCH64"
            symtab = elf.get_section_by_name(".symtab")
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
                    if sym.name not in self.stubs:
                        addr = STUB + 4 * len(self.stubs)
                        self.stubs[sym.name] = addr
                        uc.mem_write(addr, struct.pack("<I", 0xd65f03c0))
                    return self.stubs[sym.name]
                return bases[idx] + sym["st_value"]

            for name in (*HOOKS, "msm_show_resume_irqs", "readl_relaxed",
                         "base", "debug_mask" if candidate else "msm_show_resume_irq_mask",
                         *(("queue_unfreeze_event",) if candidate else
                                   ("send_unfreeze_event", "send_unfreeze_event_withpid"))):
                sym, = symtab.get_symbol_by_name(name)
                self.fn[name] = address(sym)
            for sec in elf.iter_sections():
                if sec["sh_type"] != "SHT_RELA" or sec["sh_info"] not in bases:
                    continue
                if elf.get_section(sec["sh_info"]).name != ".text":
                    continue
                for rel in sec.iter_relocations():
                    kind = rel["r_info_type"]
                    if not kind:
                        continue
                    pc = bases[sec["sh_info"]] + rel["r_offset"]
                    target = address(symtab.get_symbol(rel["r_info_sym"])) + rel["r_addend"]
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
                        raise ValueError(f"Unsupported text relocation {kind}")
                    uc.mem_write(pc, struct.pack("<I", word))
        self.candidate = candidate
        self.stub_names = {v: k for k, v in self.stubs.items()}
        self.event_entries = {v: k for k, v in self.fn.items()
                              if k in ("queue_unfreeze_event", "send_unfreeze_event",
                                       "send_unfreeze_event_withpid")}
        self.gic_mode = False
        uc.hook_add(UC_HOOK_CODE, self.service, begin=STUB, end=STUB + 0x7fff)
        addr = self.fn["readl_relaxed"]
        uc.hook_add(UC_HOOK_CODE, self.mmio_read, begin=addr, end=addr)
        for addr in self.event_entries:
            uc.hook_add(UC_HOOK_CODE, self.event, begin=addr, end=addr)
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, MEM + 0x8000)

    def put(self, addr, fmt, value):
        self.uc.mem_write(addr, struct.pack(fmt, value))

    def x(self, n):
        return self.uc.reg_read(arm.UC_ARM64_REG_X0 + n)

    def service(self, uc, pc, size, ctx):
        name = self.stub_names[pc]
        if self.gic_mode and name in ("_find_first_bit", "_find_next_bit"):
            ptr, limit = self.x(0), self.x(1)
            start = self.x(2) if name == "_find_next_bit" else 0
            data = bytes(uc.mem_read(ptr, (limit + 7) // 8))
            result = next((i for i in range(start, limit)
                           if data[i // 8] & (1 << (i % 8))), limit)
            uc.reg_write(arm.UC_ARM64_REG_X0, result)
            return
        if self.gic_mode and name == "_printk":
            self.gic_irqs.append(self.x(2) & 0xffffffff)
            return
        if name not in ("__rcu_read_lock", "__rcu_read_unlock", "_printk",
                        "__stack_chk_fail"):
            raise AssertionError(f"Unexpected service {name}")
        if name == "__stack_chk_fail":
            raise AssertionError("Stack canary failed")

    def mmio_read(self, uc, pc, size, ctx):
        assert self.gic_mode
        addr = self.x(0)
        assert MEM + 0x9000 <= addr < MEM + 0xa000
        self.gic_reads.append(addr - (MEM + 0x9000))
        value, = struct.unpack("<I", uc.mem_read(addr, 4))
        uc.reg_write(arm.UC_ARM64_REG_X0, value)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def event(self, uc, pc, size, ctx):
        name = self.event_entries[pc]
        reason = bytes(uc.mem_read(self.x(0), 32)).split(b"\0", 1)[0].decode()
        pid = self.x(2) if name != "send_unfreeze_event" else 0
        self.events.append((reason, self.x(1) & 0xffffffff, pid & 0xffffffff))
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def run(self, hook, *, sig=0, uid=10001, pid=123, flags=0, freeze=0,
            sync=1, oneway=1, space=0, null=False):
        uc = self.uc
        uc.mem_write(MEM, bytes(0x10000))
        task, cred, css, group, proc, data, legacy = (MEM + i * 0x1000 for i in range(1, 8))
        self.put(task + 0x708, "<I", pid)
        self.put(task + 0x8f8, "<Q", cred)
        self.put(task + 0xb38, "<Q", css)
        self.put(cred + 8, "<I", uid)
        self.put(css + 0x50, "<Q", group)
        self.put(css + 0x28, "<Q", legacy)
        self.put(legacy + 0xd8, "<I", flags)
        self.put(group + 0x770, "<B", freeze)
        self.put(proc + 0x48, "<Q", task)
        self.put(proc + 0x228, "<Q", space)
        self.put(data + 0x14, "<I", oneway)
        if hook == "signal_catch_for_freeze":
            args = (0, sig, 0, 0 if null else task)
        elif hook == "binder_catch_for_freeze_notify":
            args = (0, 0 if null else proc, 0, 0, 0, sync)
        else:
            args = (0, 0 if null else proc, 0, 0, data)
        for i, arg in enumerate(args):
            uc.reg_write(arm.UC_ARM64_REG_X0 + i, arg)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
        self.events = []
        uc.emu_start(self.fn[hook], STOP, count=3000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return self.events.copy()

    def run_gic(self, typer, mask, pattern):
        uc = self.uc
        self.gic_reads, self.gic_irqs = [], []
        self.gic_mode = True
        self.put(self.fn["base"], "<Q", MEM + 0x9000)
        self.put(self.fn["debug_mask" if self.candidate else "msm_show_resume_irq_mask"],
                 "<I", mask)
        self.put(MEM + 0x9004, "<I", typer)
        for i in range(32):
            self.put(MEM + 0x9180 + 4 * i, "<I", 0xffffffff if pattern & 1 else 0x55555555)
            self.put(MEM + 0x9200 + 4 * i, "<I", 0x80000001 if pattern & 2 else 0xaaaaaaaa)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
        uc.emu_start(self.fn["msm_show_resume_irqs"], STOP, count=50000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        self.gic_mode = False
        return self.gic_reads.copy(), self.gic_irqs.copy()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = Module(args.stock, False), Module(args.candidate, True)
    counts = {}
    def compare(hook, **opts):
        a, b = stock.run(hook, **opts), candidate.run(hook, **opts)
        assert a == b, (hook, opts, a, b)
        counts[hook] = counts.get(hook, 0) + 1
    for sig, flags, freeze, null in itertools.product(
            range(1, 22), (0, 2, 4, 8, 16), (0, 1), (False,)):
        compare(HOOKS[0], sig=sig, flags=flags, freeze=freeze, null=null)
    for uid, flags, freeze, sync, null in itertools.product(
            (0, 10000, 10001, 20000), (0, 2, 4, 8, 16), (0, 1), (0, 1), (False, True)):
        compare(HOOKS[1], uid=uid, flags=flags, freeze=freeze, sync=sync, null=null)
    for uid, flags, freeze, oneway, space, null in itertools.product(
            (0, 10000, 10001), (0, 2, 4, 8, 16), (0, 1), (0, 1),
            (0, 0xc800, 0xc801, 0x10000), (False, True)):
        compare(HOOKS[2], uid=uid, flags=flags, freeze=freeze,
                oneway=oneway, space=space, null=null)
    for typer, mask, pattern in itertools.product((0, 1, 2, 15, 30, 31, 0xffe0),
                                                   (0, 1), range(4)):
        a, b = stock.run_gic(typer, mask, pattern), candidate.run_gic(typer, mask, pattern)
        assert a == b, ("gic", typer, mask, pattern, a, b)
        counts["gic_mmio"] = counts.get("gic_mmio", 0) + 1
    print(json.dumps({"scope": "ARM64 hook and GIC decisions with mocked RCU, events and MMIO",
                      "stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                      "passed": counts, "total": sum(counts.values()),
                      "limitations": ["No actual tracepoint, workqueue, uevent, MMIO or device execution"]},
                     indent=2))


if __name__ == "__main__":
    main()
