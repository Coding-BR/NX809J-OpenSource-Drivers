#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare ramdisk reboot paths in ARM64 emulation with modeled kernel services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import re
import random

from unicorn import arm64_const as arm
from test_soc_fan_emulation import Module, MEM, MASK

PDEV = MEM + 0x1000
DEV = PDEV + 0x10
PRIVATE = MEM + 0x2000
CELL = MEM + 0x3000
READ_BUF = MEM + 0x3100
NODE = MEM + 0x3200
REGION = MEM + 0x3300
PARENT = MEM + 0x3400
INPUT = MEM + 0x4000
PATTERNS = MEM + 0x5000
LIMITS = MEM + 0x5100
OUTPUT = MEM + 0x5200
VALUE = MEM + 0x5400
LOG = MEM + 0xa000
ERR = MASK - 4


class Ramdisk(Module):
    def __init__(self, path):
        super().__init__(path, large_sections=True)
        if "kernel_kobj" in self.externals:
            self.u64(self.externals["kernel_kobj"], PARENT)

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c = (self.x(i) for i in range(3))
        result = 0
        if name in ("_printk", "_dev_err", "_dev_info", "_dev_warn"):
            fmt = self.string(a if name == "_printk" else b)
            first = 1 if name == "_printk" else 2
            conversions = re.findall(rb"%(?:%|zu|zx|pa|[dxsp])", fmt)
            if b"%" in re.sub(rb"%(?:%|zu|zx|pa|[dxsp])", b"", fmt):
                raise AssertionError(f"Unsupported format {fmt!r}")
            args = []
            for conversion in conversions:
                if conversion == b"%%":
                    continue
                value = self.x(first)
                first += 1
                if conversion == b"%s":
                    value = self.string(value) if value else None
                elif conversion == b"%pa":
                    value = self.read(value, 8) if value else None
                elif conversion not in (b"%zu", b"%zx", b"%p"):
                    value &= 0xffffffff
                args.append(value)
            self.events.append((name, fmt, tuple(args)))
        elif name in ("strlen", "strnlen"):
            if not a:
                raise AssertionError(f"{name} called with NULL")
            if name == "strlen":
                result = len(self.string(a))
            else:
                result = next((i for i in range(b) if not self.read(a + i, 1)), b)
        elif name == "strstr":
            if not a or not b:
                raise AssertionError("strstr called with NULL")
            index = self.string(a).find(self.string(b))
            result = a + index if index >= 0 else 0
        elif name == "strnstr":
            haystack = bytes(uc.mem_read(a, c)).split(b"\0", 1)[0]
            index = haystack.find(self.string(b))
            result = a + index if index >= 0 else 0
        elif name == "memchr":
            index = bytes(uc.mem_read(a, c)).find(bytes([b & 255])) if c else -1
            result = a + index if index >= 0 else 0
        elif name in ("memcpy", "strncpy"):
            if name == "memcpy":
                data = bytes(uc.mem_read(b, c)) if c else b""
            else:
                data = self.string(b)[:c].ljust(c, b"\0")
            self.put(a, data)
            result = a
        elif name == "devm_kmalloc":
            self.events.append((name, b, c))
            if not self.options.get("alloc_fail"):
                self.put(PRIVATE, bytes(b))
                result = PRIVATE
        elif name == "kobject_init_and_add":
            self.events.append((name, self.string(self.x(3)), self.x(2) == PARENT))
            result = self.options.get("kobj_error", 0)
        elif name == "sysfs_create_group":
            self.events.append((name,))
            result = self.options.get("group_error", 0)
        elif name in ("kobject_put", "kobject_del", "kfree"):
            self.events.append((name,))
        elif name == "nvmem_cell_get":
            self.events.append((name, self.string(b)))
            result = ERR if self.options.get("get_error") else CELL
        elif name == "nvmem_cell_read":
            self.events.append((name, a == CELL))
            if self.options.get("read_error"):
                result = ERR
            else:
                self.u64(b, self.options.get("read_length", 1))
                self.byte(READ_BUF, self.options.get("read_value", 0xa5))
                result = READ_BUF
        elif name == "nvmem_cell_write":
            self.events.append((name, a == CELL, bytes(uc.mem_read(b, c)), c))
            result = self.options.get("write_error", 0)
        elif name == "__of_parse_phandle_with_args":
            self.events.append((name, self.string(b), c, self.x(3), self.x(4)))
            if self.options.get("parse_error"):
                result = -22
            elif not self.options.get("null_node"):
                self.u64(self.x(5), NODE)
        elif name == "of_reserved_mem_lookup":
            self.events.append((name, a == NODE))
            result = 0 if self.options.get("lookup_error") else REGION
        elif name == "devm_ioremap_wc":
            self.events.append((name, a == DEV, b, c))
            result = 0 if self.options.get("map_error") else LOG
        elif name == "devm_iounmap":
            self.events.append((name, a == DEV, b == LOG))
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def reset(self, options=None):
        self.options = options or {}
        self.events = []

    def write_case(self, length, pointer, active, cell, value, rc):
        self.reset({"write_error": rc})
        self.u64(self.symbols["ramdisk_rb"], PRIVATE if active else 0)
        self.u64(PRIVATE, DEV)
        self.u64(PRIVATE + 104, cell)
        self.byte(VALUE, value)
        self.byte(self.symbols["saved_ramdisk_buf"], 0x5a)
        ret = self.invoke("zte_ramdisk_reboot_write", VALUE if pointer else 0, length)
        return ret & 0xffffffff, self.read(self.symbols["saved_ramdisk_buf"], 1), self.events

    def extract_case(self, name, line, capacity):
        self.reset()
        self.u64(PRIVATE, DEV)
        self.put(INPUT, line + b"\0")
        self.put(OUTPUT, b"\xa5" * 512)
        ret = self.invoke(name, PRIVATE, INPUT, OUTPUT, capacity)
        return ret & 0xffffffff, bytes(self.uc.mem_read(OUTPUT, 512)), self.events

    def scan_case(self, line, limits, size, num_patterns=2):
        self.reset()
        self.u64(PRIVATE, DEV)
        self.u64(PRIVATE + 120, size)
        self.u64(PRIVATE + 128, LOG)
        self.put(LOG, line + bytes(0x3000 - len(line)))
        self.put(INPUT, b"OCP Occured: \0")
        self.put(INPUT + 32, b"Serial Number\0")
        self.u64(PATTERNS, INPUT)
        self.u64(PATTERNS + 8, INPUT + 32)
        for i, limit in enumerate(limits):
            self.u32(LIMITS + 4 * i, limit)
        self.put(OUTPUT, bytes(256))
        ret = self.invoke("zte_check_xbl_log_lines", PRIVATE, PATTERNS, num_patterns, LIMITS, OUTPUT)
        return (ret & 0xffffffff, bytes(self.uc.mem_read(OUTPUT, 256)),
                self.read(LIMITS, 8), self.events)

    def probe_case(self, line, options, initial):
        self.reset(options)
        self.put(PDEV, bytes(0x400))
        self.u64(DEV + 0x2e8, NODE)
        self.u64(REGION + 0x18, 0x12340000)
        self.u64(REGION + 0x20, len(line))
        self.put(LOG, line + b"\0")
        self.put(self.symbols["extract_buffer"], initial.ljust(128, b"\0"))
        self.u64(self.symbols["ramdisk_rb"], 0)
        self.byte(self.symbols["read_ramdisk_buf"], 0x5a)
        ret = self.invoke("zte_ramdisk_reboot_probe", PDEV)
        private = self.read(self.symbols["ramdisk_rb"], 8)
        # Compare only initialized public fields, avoiding kernel object internals.
        fields = None
        if private:
            fields = tuple(self.read(private + off, 8) for off in (0, 104, 112, 120, 128))
        return (ret & 0xffffffff, self.read(PDEV + 0xa8, 8) == PRIVATE, fields,
                self.read(self.symbols["read_ramdisk_buf"], 1),
                bytes(self.uc.mem_read(self.symbols["extract_buffer"], 128)), self.events)

    def removal_case(self, options):
        result = self.probe_case(b"abc\r\n", options, b"")
        assert result[0] == 0
        before = self.read(self.symbols["ramdisk_rb"], 8)
        assert before == PRIVATE
        self.events = []
        self.invoke("zte_ramdisk_reboot_remove", PDEV)
        after = self.read(self.symbols["ramdisk_rb"], 8)
        # The model does not free devres or dereference the pointer after removal.
        return before, after, self.events


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    stock, candidate = Ramdisk(args.stock), Ramdisk(args.candidate)
    counts, failures = {}, []

    def compare(group, case, left, right):
        counts[group] = counts.get(group, 0) + 1
        if left != right:
            failures.append({"group": group, "case": repr(case)})

    for case in itertools.product((0, 1, 2, 0xffffffff), (False, True),
                                  (False, True), (0, CELL, ERR), (0, 0x81, 0xff), (-5, 0, 1)):
        compare("write", case, stock.write_case(*case), candidate.write_case(*case))
    for cell, rc in itertools.product(
            (MASK - 4096, MASK - 4095, MASK - 4094, MASK - 1, MASK), (-5, 0, 1)):
        case = (1, True, True, cell, 0x81, rc)
        compare("write_error_pointer_boundary", case, stock.write_case(*case), candidate.write_case(*case))
    lines = (b"", b"abc", b" = ", b"Serial Number = ABC",
             b"OCP Occured: foo Status: ok", b"OCP Occured: Status: ",
             b" = x", b" = " + b"x" * 100)
    for case in itertools.product(("extract_sn_info", "extract_ocp_info"), lines,
                                  (0, 1, 2, 8, 64, 256)):
        compare("extract", case, stock.extract_case(*case), candidate.extract_case(*case))
    logs = (b"", b"\n", b"\r\n", b"abc", b"abc\r\n",
            b"Serial Number = ABC\r\nOCP Occured: railStatus: fault\r\n",
            b"OCP Occured: railStatus: fault\nSerial Number = ABC\n",
            b"x" * 129 + b"Serial Number = ABC\r\n",
            b"Serial Number = ABC\r\nSerial Number = DEF\r\n")
    for line, limits in itertools.product(logs, ((1, 1), (0, 1), (1, 0), (0, 0), (2, 2))):
        for size in sorted({0, len(line), max(0, len(line) - 1)}):
            case = (line, limits, size)
            compare("scan", case, stock.scan_case(*case), candidate.scan_case(*case))
    # Reproducible boundary and mixed-line coverage, including embedded NULs.
    rng = random.Random(809)
    fragments = (b"abc", b"\r", b"\n", b"\0", b"Serial Number = 123",
                 b"OCP Occured: railStatus: fault", b"x" * 127, b"x" * 129)
    for _ in range(600):
        line = b"".join(rng.choice(fragments) for _ in range(rng.randrange(1, 14)))
        limits = (rng.randrange(-1, 4), rng.randrange(-1, 4))
        case = (line, limits, rng.randrange(len(line) + 1), rng.randrange(3))
        compare("scan_fuzz", case, stock.scan_case(*case), candidate.scan_case(*case))
    options = ({}, {"alloc_fail": True}, {"kobj_error": -12}, {"group_error": -5},
               {"get_error": True}, {"read_error": True}, {"read_length": 0},
               {"read_length": 2}, {"parse_error": True}, {"null_node": True},
               {"lookup_error": True}, {"map_error": True})
    for line, opt, initial in itertools.product(logs, options, (b"", b"previous")):
        case = (line, opt, initial)
        compare("probe", case, stock.probe_case(*case), candidate.probe_case(*case))
    for opt in ({}, {"get_error": True}, {"read_error": True},
                {"parse_error": True}, {"map_error": True}):
        compare("remove_global_pointer", opt, stock.removal_case(opt), candidate.removal_case(opt))
    report = {
        "scope": "ARM64 emulation of selected write, extract, scan and probe paths with modeled kernel services. No device or hardware test.",
        "limits": "Removal checks the global pointer only. Device-managed memory is not freed or dereferenced afterward.",
        "stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
        "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
        "cases": counts, "mismatches": len(failures), "first_mismatches": failures[:20],
    }
    text = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.write_text(text)
    print(text, end="")
    raise SystemExit(bool(failures))


if __name__ == "__main__":
    main()
