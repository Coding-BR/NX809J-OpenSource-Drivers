#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare Q6V5 paths in ARM64 emulation. No device access."""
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


class Module:
    def __init__(self, path, entry_names=None):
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

            for name in entry_names or ("q6v5_fatal_interrupt", "q6v5_wdog_interrupt",
                         "qcom_q6v5_wait_for_start", "qcom_q6v5_init", "ss_atomic_panic_intval",
                         "zlog_q6v5_client", "q6v5_ready_interrupt", "q6v5_handover_interrupt",
                         "q6v5_stop_interrupt", "qcom_q6v5_crash_handler_work"):
                sym, = tab.get_symbol_by_name(name)
                self.symbols[name] = address(sym)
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
                    target = address(tab.get_symbol(rel["r_info_sym"])) + rel["r_addend"]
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

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c = self.x(0), self.x(1), self.x(2)
        result = 0
        if name == "arch_timer_read_counter_fn":
            result = 123456
        elif name == "completion_done":
            result = int(bool(self.options["done"]))
        elif name == "complete":
            self.events.append((name, a - self.q))
        elif name == "wait_for_completion_timeout":
            self.events.append((name, a - self.q, b))
            result = self.options["wait"]
        elif name == "disable_irq":
            self.events.append((name, a & 0xffffffff))
        elif name == "qcom_smem_get":
            stack = (b & 0xffffffff) == 102
            kind = self.options["stack"] if stack else self.options["message"]
            self.events.append((name, a & 0xffffffff, b & 0xffffffff))
            self.u64(c, 0 if kind in ("error", "null", "empty", "zero") else 12)
            if kind == "error":
                result = MASK - 21
            elif kind == "null":
                result = 0
            else:
                result = MEM + (0x5400 if stack else 0x5300)
                self.put(result, b"\0" if kind == "empty" else b"crash text!\0")
                if kind == "zero":
                    self.u64(c, 0)
        elif name == "strstr":
            pos = self.string(a).find(self.string(b))
            result = a + pos if pos >= 0 else 0
        elif name == "strcmp":
            l, r = self.string(a), self.string(b)
            result = (l > r) - (l < r)
        elif name == "glob_match":
            import fnmatch
            result = int(fnmatch.fnmatchcase(self.string(b), self.string(a)))
        elif name in ("_dev_err", "_dev_info"):
            fmt = self.string(b)
            values = tuple(self.x(i) & 0xff for i in range(2, 4 if b"skip clear" in fmt else 3)) if fmt.startswith(b"ztedbg") and b"%x" in fmt else ()
            self.logs.append((name, fmt, values))
        elif name == "zlog_client_record":
            self.events.append((name, self.string(b), self.string(c)))
        elif name == "zlog_client_notify":
            self.events.append((name, b & 0xffffffff))
        elif name == "qcom_notify_early_ssr_clients":
            self.events.append((name,))
        elif name == "queue_work_on":
            self.events.append((name, a & 0xffffffff, c - self.q))
            result = 1
        elif name == "__pm_stay_awake":
            self.events.append((name,))
        elif name == "rproc_report_crash":
            self.events.append((name, b & 0xffffffff))
        elif name == "__traceiter_rproc_qcom_event":
            self.events.append((name,))
        elif name == "preempt_schedule_notrace":
            self.events.append((name,))
        elif name == "__init_swait_queue_head":
            self.events.append((name, a - self.q))
        elif name == "wakeup_source_register":
            self.events.append((name, self.string(b)))
            result = 0 if self.options.get("fail") == "wake" else MEM + 0x4200
        elif name == "platform_get_irq_byname":
            irq = self.string(b).decode()
            self.events.append((name, irq))
            result = -6 if self.options.get("fail") == "irq:" + irq else 40 + ("wdog", "fatal", "ready", "handover", "stop-ack").index(irq)
        elif name == "devm_request_threaded_irq":
            irq = self.string(self.x(5)).decode()
            handler = next((key for key, addr in self.symbols.items() if addr == self.x(3)), "unknown")
            self.events.append((name, b, self.x(4), irq, handler))
            result = -16 if self.options.get("fail") == "request:" + irq else 0
        elif name == "zlog_register_client":
            self.events.append((name,))
            result = 0 if self.options.get("fail") == "zlog" else MEM + 0x4300
        elif name == "disable_irq":
            self.events.append((name, a & 0xffffffff))
        elif name == "devm_qcom_smem_state_get":
            self.events.append((name, self.string(b)))
            self.u32(c, 3)
            result = -517 if self.options.get("fail") == "state" else MEM + 0x4500
        elif name == "devm_kstrdup_const":
            self.events.append((name, self.string(b) if b else b""))
            result = 0 if self.options.get("fail") == "duplicate" or not b else MEM + 0x5500
        elif name == "qmp_get":
            self.events.append((name,))
            result = {"absent": -19, "defer": -517}.get(self.options.get("qmp"), MEM + 0x4600)
        elif name == "qmp_put":
            self.events.append((name, a == MEM + 0x4600))
        elif name == "devm_of_icc_get":
            key = self.string(b).decode()
            self.events.append((name, key))
            result = {"absent": -61, "defer": -517}.get(self.options.get(key), MEM + (0x4700 if key == "rproc_ddr" else 0x4800))
        elif name == "dev_err_probe":
            self.events.append((name, b & 0xffffffff, self.string(c)))
            result = b
        elif name == "__stack_chk_fail":
            raise AssertionError("Stack canary failed")
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def invoke(self, name, *args):
        for i, value in enumerate(args[:8]):
            self.uc.reg_write(arm.UC_ARM64_REG_X0 + i, value & MASK)
        self.uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        sp = STACK + 0x3ff0
        self.uc.reg_write(arm.UC_ARM64_REG_SP, sp)
        if len(args) > 8:
            self.u64(sp, args[8])
        self.uc.emu_start(self.symbols[name], STOP, count=30000)
        assert self.uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return self.x(0)

    def setup(self, options):
        self.options, self.events, self.logs = options, [], []
        self.put(MEM, bytes(0x10000))
        self.q = MEM + 0x1000
        rp, dev, head = MEM + 0x2000, MEM + 0x3000, MEM + 0x4000
        self.u64(self.q, dev)
        self.u64(self.q + 8, rp)
        self.u64(self.q + 0x58, MEM + 0x4100 if options["ssr"] else 0)
        self.u32(self.q + 0x110, 101)
        self.u32(self.q + 0x114, 0 if options["stack"] == "absent" else 102)
        self.u32(self.q + 0x118, 7)
        self.byte(self.q + 0x11c, options["running"])
        self.u64(self.q + 0x130, 19)
        self.byte(self.q + 0x140, options["early"])
        self.u64(self.q + 0x148, head)
        self.u64(self.q + 0x150, MEM + 0x4200)
        self.u64(rp + 0x18, MEM + 0x5000)
        self.put(MEM + 0x5000, options["name"].encode() + b"\0")
        self.u64(dev + 0x70, MEM + 0x5100)
        self.put(MEM + 0x5100, b"test-device\0")
        self.byte(rp + 0x4b4, options["disabled"])
        if options["pattern"]:
            node = head + 0x100
            self.u64(head, node)
            self.u64(head + 8, node)
            self.u64(node, head)
            self.u64(node + 8, head)
            self.put(node + 16, b"crash*\0")
        else:
            self.u64(head, head)
            self.u64(head + 8, head)
        self.u32(self.symbols["ss_atomic_panic_intval"], options["marker"])
        self.u64(self.symbols["zlog_q6v5_client"], MEM + 0x4300 if options["zlog"] else 0)
        if "system_unbound_wq" in self.externals:
            self.u64(self.externals["system_unbound_wq"], MEM + 0x4400)
        if "arch_timer_read_counter" in self.externals:
            fn = STUB + 0xf000
            self.names[fn] = "arch_timer_read_counter_fn"
            self.put(fn - 4, struct.pack("<I", 0xc006287d))
            self.put(fn, struct.pack("<I", 0xd65f03c0))
            self.u64(self.externals["arch_timer_read_counter"], fn)

    def run(self, name, options):
        self.setup(options)
        if name == "qcom_q6v5_init":
            self.put(MEM + 0x5600, b"load-state\0")
            result = self.invoke(name, self.q, MEM + 0x6000, MEM + 0x2000, 101, 102, 7,
                                 0 if options.get("no_load") else MEM + 0x5600,
                                 int(options["early"]), MEM + 0x5700)
            fields = {"pointers": [self.read(self.q + off, 8) for off in
                                   (0, 8, 0x10, 0x18, 0x20, 0x28, 0x30, 0x58, 0x120, 0x128, 0x150)],
                      "irqs": [self.read(self.q + off, 4) for off in (0x40, 0x44, 0x48, 0x4c, 0x50)],
                      "marker_fields": [self.read(self.q + off, size) for off, size in
                                        ((0x20, 4), (0x24, 4), (0x110, 4), (0x114, 4),
                                         (0x118, 4), (0x140, 1))],
                      "zlog_registered": self.read(self.symbols["zlog_q6v5_client"], 8) != 0,
                      "crash_work_initialized": self.read(self.q + 0x80, 8) == self.symbols["qcom_q6v5_crash_handler_work"]}
            return {"result": result & 0xffffffff, "events": self.events, "logs": self.logs, **fields}
        if name == "qcom_q6v5_wait_for_start":
            result = self.invoke(name, self.q, options["timeout"])
        else:
            result = self.invoke(name, 33, self.q)
        return {
            "result": result & 0xffffffff, "events": self.events,
            "logs": self.logs,
            "marker": self.read(self.symbols["ss_atomic_panic_intval"], 4),
            "running": self.read(self.q + 0x11c, 1),
            "crash_seq": self.read(self.q + 0x138, 8),
            "recovery_disabled": self.read(MEM + 0x2000 + 0x4b4, 1),
            "always_ssr": self.read(self.q + 0x141, 1),
        }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = Module(args.stock), Module(args.candidate)
    counts, differences = {}, []
    base = dict(done=False, wait=1, timeout=100, stack="absent", message="valid",
                ssr=True, running=True, early=False, disabled=False, pattern=False,
                name="remoteproc-mss", marker=ord("9"), zlog=True)

    def compare(name, changes):
        options = {**base, **changes}
        left, right = stock.run(name, options), candidate.run(name, options)
        counts[name] = counts.get(name, 0) + 1
        if left != right:
            fields = [key for key in left if left[key] != right[key]]
            differences.append({"function": name, "options": changes, "fields": fields})
            if len(differences) <= 3:
                import sys
                print(json.dumps({"options": changes, "stock": left, "candidate": right}), file=sys.stderr)

    for name, message, stack, running, disabled, zlog, early, pattern, proc, ssr, done in itertools.product(
            ("q6v5_fatal_interrupt", "q6v5_wdog_interrupt"),
            ("valid", "empty", "error", "null", "zero"),
            ("absent", "valid", "error", "empty"),
            (False, True), (False, True), (False, True), (False, True), (False, True),
            ("remoteproc-mss", "remoteproc-adsp", "remoteproc-unknown"), (False, True), (False, True)):
        compare(name, dict(message=message, stack=stack, running=running, disabled=disabled,
                           zlog=zlog, early=early, pattern=pattern, name=proc, ssr=ssr, done=done))
    for name, marker, wait, timeout in itertools.product(
            ("remoteproc-mss", "remoteproc-adsp", "remoteproc-unknown"),
            ("9", "M", "A", "U", "2"), (0, 1, 20), (-1, 0, 1000)):
        compare("qcom_q6v5_wait_for_start", dict(name=name, marker=ord(marker), wait=wait, timeout=timeout))
    failures = ["wake", "zlog", "state", "duplicate"]
    for irq in ("wdog", "fatal", "ready", "handover", "stop-ack"):
        failures.extend(("irq:" + irq, "request:q6v5 " + ("stop" if irq == "stop-ack" else irq)))
    for fail, qmp, path, crypto, no_load, early in itertools.product(
            (None, *failures), (None, "absent", "defer"), (None, "absent", "defer"),
            (None, "absent", "defer"), (False, True), (False, True)):
        compare("qcom_q6v5_init", dict(fail=fail, qmp=qmp, rproc_ddr=path,
                crypto_ddr=crypto, no_load=no_load, early=early))
    print(json.dumps({"stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                      "cases": counts, "differing_cases": len(differences),
                      "differences": differences,
                      "limitations": ["Kernel services and time counter are mocked",
                                      "Logs compare format strings and hexadecimal ztedbg arguments only",
                                      "Static trace keys retain their unpatched default state",
                                      "No real interrupts, concurrency, hardware or kernel execution"]},
                     indent=2))
    if differences:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
