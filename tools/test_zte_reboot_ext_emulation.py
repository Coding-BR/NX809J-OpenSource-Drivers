#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare selected reboot-extension paths in ARM64 emulation. No device access."""
import argparse
import hashlib
import itertools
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
    def __init__(self, path, private_size):
        self.private_size = private_size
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

            for name in ("entry_panic", "fill_nvmem_buf", "count_format_args",
                         "save_panic_buf_data_to_nvmem", "zte_reboot_ext_probe",
                         "zte_reboot_ext_panic", "zte_reboot_ext_remove",
                         "saved_nvmem_buf", "read_nvmem_buf", "once_entry_panic_count"):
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
        if "kernel_kobj" in self.externals:
            self.put(self.externals["kernel_kobj"], struct.pack("<Q", MEM + 0x7000))
        uc.hook_add(UC_HOOK_CODE, self.service, begin=STUB, end=STUB + 0x7fff)
        self.panics = []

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

    def log_arguments(self, fmt, first_register):
        # The test corpus uses a bounded set of conversions. Compare the
        # arguments actually forwarded to printk, including caller formats.
        pattern = rb"%(?:%|zu|0?[0-9]*[dxsip])"
        conversions = re.findall(pattern, fmt)
        if b"%" in re.sub(pattern, b"", fmt):
            raise AssertionError(f"Unsupported driver log format {fmt!r}")
        values = []
        register = first_register
        for conversion in conversions:
            if conversion == b"%%":
                continue
            if register < 8:
                value = self.x(register)
            else:
                sp = self.uc.reg_read(arm.UC_ARM64_REG_SP)
                value, = struct.unpack("<Q", self.uc.mem_read(sp + 8 * (register - 8), 8))
            register += 1
            if conversion.endswith(b"s"):
                values.append(self.string(value) if value else None)
            elif conversion in (b"%zu", b"%p"):
                values.append(value)
            else:
                value &= 0xffffffff
                if conversion.endswith((b"d", b"i")) and value & 0x80000000:
                    value -= 1 << 32
                values.append(value)
        return tuple(values)

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c = self.x(0), self.x(1), self.x(2)
        result = 0
        if name in ("_printk", "_dev_info", "_dev_err"):
            fmt = self.string(a if name == "_printk" else b)
            self.logs.append((name, fmt, self.log_arguments(fmt, 1 if name == "_printk" else 2)))
        if name == "strlen":
            result = len(self.string(a))
        elif name == "strcmp":
            left, right = self.string(a), self.string(b)
            result = (left > right) - (left < right)
        elif name == "memchr":
            data = bytes(uc.mem_read(a, self.x(2)))
            idx = data.find(bytes([b & 255]))
            result = a + idx if idx >= 0 else 0
        elif name == "memcpy":
            self.memory_ops.append((name, a, b, c))
            self.put(a, bytes(uc.mem_read(b, c)) if c else b"")
            result = a
        elif name == "memset":
            self.memory_ops.append((name, a, b & 255, c))
            self.put(a, bytes([b & 255]) * c)
            result = a
        elif name == "snprintf":
            assert self.string(c) == b"%s%s"
            value = self.string(self.x(3)) + self.string(self.x(4))
            if b:
                self.put(a, value[:b - 1] + b"\0")
            result = len(value)
        elif name == "panic":
            fmt = self.string(a)
            self.panics.append((fmt, self.log_arguments(fmt, 1)))
            self.terminal = True
            uc.emu_stop()
        elif name == "nvmem_cell_write":
            self.writes.append((a, bytes(uc.mem_read(b, c))))
            result = c
        elif name == "devm_kmalloc":
            assert b == self.private_size, (b, self.private_size)
            self.calls.append((name, "private_data"))
            result = 0 if self.options.get("alloc_fail") else MEM + 0x4000
            if result:
                self.put(result, bytes(b))
        elif name == "kobject_init_and_add":
            self.calls.append((name, self.string(self.x(3))))
            result = self.options.get("kobj_error", 0)
        elif name == "sysfs_create_group":
            self.calls.append((name,))
            result = self.options.get("sysfs_error", 0)
        elif name in ("kobject_put", "kobject_del", "kfree"):
            if name != "kfree":
                self.calls.append((name,))
        elif name == "nvmem_cell_get":
            cell = self.string(b)
            self.calls.append((name, cell))
            idx = (b"vendor_zlog_ss", b"vendor_zlog_w", b"vendor_zlog_p",
                   b"vendor_zlog_panic_ext").index(cell)
            mode = self.options.get("cell_modes", ("ok",) * 4)[idx]
            result = MASK - 4 if self.options.get("get_fail") == idx or mode == "get_fail" else MEM + 0x5000 + idx * 0x100
        elif name == "nvmem_cell_read":
            idx = (a - MEM - 0x5000) // 0x100
            self.calls.append((name, idx))
            mode = self.options.get("cell_modes", ("ok",) * 4)[idx]
            if self.options.get("read_fail") == idx or mode == "read_fail":
                result = MASK - 4
            else:
                length = 0 if self.options.get("empty") == idx or mode == "empty" else 1
                self.put(b, struct.pack("<Q", length))
                result = MEM + 0x6000 + idx * 0x100
                self.put(result, bytes([65 + idx]))
        elif name == "register_kretprobe":
            self.calls.append((name,))
            result = self.options.get("probe_error", 0)
        elif name == "atomic_notifier_chain_register":
            self.calls.append((name,))
        elif name in ("atomic_notifier_chain_unregister", "unregister_kretprobe"):
            self.calls.append((name,))
        elif name == "get_ss_panic_buf_byte":
            result = self.options.get("ss_panic", 0)
        elif name in ("_printk", "_dev_info", "_dev_err"):
            pass
        elif name == "__stack_chk_fail":
            raise AssertionError("Stack canary failed")
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def invoke(self, name, *args):
        for i, value in enumerate(args):
            self.uc.reg_write(arm.UC_ARM64_REG_X0 + i, value & MASK)
        self.uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        self.uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
        self.uc.emu_start(self.symbols[name], STOP, count=30000)
        assert self.terminal or self.uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return self.x(0)

    def reset(self):
        self.put(MEM, bytes(0x10000))
        self.put(self.symbols["saved_nvmem_buf"], b"1234abcdefgh")
        self.put(self.symbols["read_nvmem_buf"], b"567856785678")
        self.put(self.symbols["once_entry_panic_count"], bytes(4))
        self.panics = []
        self.writes = []
        self.calls = []
        self.memory_ops = []
        self.logs = []
        self.options = {}
        self.terminal = False

    def panic_case(self, fmt, strings, repeat):
        self.reset()
        if fmt is not None:
            self.put(MEM + 0x1000, fmt + b"\0")
        regs = [MEM + 0x1000 if fmt is not None else 0]
        for i, value in enumerate(strings):
            addr = MEM + 0x2000 + i * 0x200
            if isinstance(value, int):
                regs.append(value & MASK)
            else:
                if value is not None:
                    self.put(addr, value + b"\0")
                regs.append(addr if value is not None else 0)
        regs += [42] * (8 - len(regs))
        self.put(MEM + 0x800, struct.pack("<8Q", *regs))
        for _ in range(repeat):
            self.invoke("entry_panic", 0, MEM + 0x800)
            if self.terminal:
                break
        saved = bytes(self.uc.mem_read(self.symbols["saved_nvmem_buf"], 12))
        count = bytes(self.uc.mem_read(self.symbols["once_entry_panic_count"], 4))
        return saved, count, self.panics.copy(), self.logs[:]

    def fill_case(self, first, fmt, offset, length):
        self.reset()
        for addr, value in ((MEM + 0x1000, first), (MEM + 0x2000, fmt)):
            if value is not None:
                self.put(addr, value + b"\0")
        dest = MEM + 0x3000
        self.put(dest, bytes([0xa5]) * 96)
        self.invoke("fill_nvmem_buf", MEM + 0x1000 if first is not None else 0,
                    MEM + 0x2000 if fmt is not None else 0, dest, offset, length)
        return bytes(self.uc.mem_read(dest, 96)), self.memory_ops[:]

    def count_case(self, fmt, null_index=False):
        self.reset()
        if fmt is not None:
            self.put(MEM + 0x1000, fmt + b"\0")
        self.put(MEM + 0x2000, struct.pack("<I", 0xa5a5a5a5))
        ret = self.invoke("count_format_args", MEM + 0x1000 if fmt is not None else 0,
                          0 if null_index else MEM + 0x2000)
        return ret & 0xffffffff, bytes(self.uc.mem_read(MEM + 0x2000, 4))

    def save_case(self, cells, null=False, saved=b"1234abcdefgh"):
        self.reset()
        assert len(saved) == 12
        self.put(self.symbols["saved_nvmem_buf"], saved)
        for i, cell in enumerate(cells):
            self.put(MEM + 0x3000 + 0x80 + 8 * i, struct.pack("<Q", cell))
        self.invoke("save_panic_buf_data_to_nvmem", 0 if null else MEM + 0x3000)
        return self.writes.copy(), self.logs[:]

    def probe_case(self, **options):
        self.reset()
        self.options = options
        result = self.invoke("zte_reboot_ext_probe", MEM + 0x9000) & 0xffffffff
        read = bytes(self.uc.mem_read(self.symbols["read_nvmem_buf"], 12))
        bound = struct.unpack("<Q", self.uc.mem_read(MEM + 0x90a8, 8))[0] != 0
        return result, read, bound, self.calls.copy(), self.writes.copy(), self.logs[:]

    def lifecycle_case(self, modes, panic_byte, probe_error=0):
        self.reset()
        self.options = {"cell_modes": modes, "ss_panic": panic_byte, "probe_error": probe_error}
        result = self.invoke("zte_reboot_ext_probe", MEM + 0x9000) & 0xffffffff
        assert result == 0
        data, = struct.unpack("<Q", self.uc.mem_read(MEM + 0x90a8, 8))
        assert data
        notify = self.invoke("zte_reboot_ext_panic", data + 104, 0, 0) & 0xffffffff
        self.invoke("zte_reboot_ext_remove", MEM + 0x9000)
        saved = bytes(self.uc.mem_read(self.symbols["saved_nvmem_buf"], 12))
        return notify, saved, self.calls.copy(), self.writes.copy(), self.logs[:]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    p.add_argument("--candidate-private-size", type=int, default=168)
    p.add_argument("--stock-cleanup", action="store_true",
                   help="Check the experimental unconditional kretprobe removal")
    a = p.parse_args()
    modules = [Module(a.stock, 160), Module(a.candidate, a.candidate_private_size)]
    counts = {}
    formats = (None, b"", b"plain", b"%s", b"%d %s", b"%s %s", b"%% %s",
               b"%08x %s", b"%*s", b"%p", b"%s %*d", b"%d%d%d%d",
               b"%s" * 7, b"a" * 234, b"a" * 235, b"a" * 300)
    for fmt, value, repeat in itertools.product(formats,
            (None, b"hello", b"panicinpanic", b"long message"), (1, 2)):
        results = [m.panic_case(fmt, [value] * 7, repeat) for m in modules]
        assert results[0] == results[1], (fmt, value, repeat, results)
        counts["panic_entry"] = counts.get("panic_entry", 0) + 1
    for index, value in itertools.product(range(7), (None, b"panicinpanic")):
        fmt = b"%d " * index + b"%s"
        registers = [b"other"] * 7
        registers[index] = value
        values = [m.panic_case(fmt, registers, 1) for m in modules]
        assert values[0] == values[1], ("panic_argument", index, value, values)
        counts["panic_argument_position"] = counts.get("panic_argument_position", 0) + 1
    # Distinct scalar values and strings expose swapped or omitted printk
    # arguments. Formats with more than three conversions take the fallback.
    forwarded = (
        (b"%d", [-1]), (b"%08x", [0xdeadbeef]),
        (b"%d %d", [-123, 0x7fffffff]),
        (b"%p %d", [0x12345678, -123]),
        (b"%d %x %s", [0xffffffff, 0xdeadbeef, b"detail"]),
        (b"%s %x %d", [b"detail", 0x87654321, 0]),
        (b"%% %s", [b"detail"]),
        (b"%s %d %x %d", [b"detail", 1, 2, 3]),
    )
    for fmt, registers in forwarded:
        values = [m.panic_case(fmt, registers, 1) for m in modules]
        assert values[0] == values[1], ("panic_printk_arguments", fmt, values)
        counts["panic_printk_arguments"] = counts.get("panic_printk_arguments", 0) + 1
    for first, fmt, offset, length in itertools.product(
            (None, b"", b"x", b"hello"), (None, b"", b"fmt", b"long format"),
            (0, 3, 15), (0, 1, 4, 12, 32)):
        values = [m.fill_case(first, fmt, offset, length) for m in modules]
        assert values[0] == values[1], ("fill", first, fmt, offset, length)
        counts["fill"] = counts.get("fill", 0) + 1
    formats = [None, b""] + [b"".join(parts) for n in range(1, 5)
                             for parts in itertools.product((b"%", b"s", b"d", b"*", b"0", b"a"), repeat=n)]
    for fmt, null_index in itertools.product(formats, (False, True)):
        values = [m.count_case(fmt, null_index) for m in modules]
        assert values[0] == values[1], ("count", fmt, null_index, values)
        counts["count"] = counts.get("count", 0) + 1
    for cells, null in itertools.product(itertools.product((0, 0x1234, MASK - 4), repeat=4),
                                         (False, True)):
        values = [m.save_case(cells, null) for m in modules]
        assert values[0] == values[1], ("save", cells, null, values)
        counts["nvmem_write_decisions"] = counts.get("nvmem_write_decisions", 0) + 1
    probes = [{}, {"alloc_fail": True}, {"kobj_error": -12}, {"sysfs_error": -12},
              {"probe_error": -22}]
    probes += [{fault: idx} for fault in ("get_fail", "read_fail", "empty") for idx in range(4)]
    for opts in probes:
        values = [m.probe_case(**opts) for m in modules]
        assert values[0] == values[1], ("probe", opts, values)
        counts["probe"] = counts.get("probe", 0) + 1
    for modes, panic_byte in itertools.product(
            itertools.product(("ok", "get_fail", "read_fail", "empty"), repeat=4), (0, 0x5a, 255)):
        values = [m.lifecycle_case(modes, panic_byte) for m in modules]
        assert values[0] == values[1], ("lifecycle", modes, panic_byte, values)
        counts["probe_panic_remove"] = counts.get("probe_panic_remove", 0) + 1
    # Stock unregisters even after a failed kretprobe registration. The
    # candidate tracks registration and avoids unregistering an inactive probe.
    for error in (-1, -12, -22, -16):
        stock_result, candidate_result = [m.lifecycle_case(("ok",) * 4, 0x5a, error) for m in modules]
        if a.stock_cleanup:
            assert stock_result == candidate_result, ("stock_cleanup", error, stock_result, candidate_result)
            counts["stock_failed_kretprobe_cleanup"] = counts.get("stock_failed_kretprobe_cleanup", 0) + 1
            continue
        assert stock_result[:2] == candidate_result[:2] and stock_result[3:] == candidate_result[3:], ("probe_failure_state", error)
        assert stock_result[2][-1] == ("unregister_kretprobe",)
        assert candidate_result[2] == stock_result[2][:-1], ("probe_failure_cleanup", error, stock_result[2], candidate_result[2])
        counts["failed_kretprobe_cleanup_difference"] = counts.get("failed_kretprobe_cleanup_difference", 0) + 1
    print(json.dumps({"scope": "ARM64 panic entry, buffer, format counting, NVMEM and probe decisions",
                      "checks": ["buffer contents and copy/zeroing calls",
                                 "log format strings, typed arguments for the test corpus and call order",
                                 "NVMEM writes and probe, panic notifier and removal decisions"],
                      "stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                      "passed": counts, "total": sum(counts.values()),
                      "limitations": ["Selected caller format arguments are compared without kernel printf rendering",
                                      ("Experimental candidate unregisters even after a failed registration"
                                       if a.stock_cleanup else "Candidate skips unregistering a failed kretprobe registration"),
                                      "No actual panic, NVMEM or kernel execution"]},
                     indent=2))


if __name__ == "__main__":
    main()
