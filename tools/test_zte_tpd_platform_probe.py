#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare early platform-probe exits without accessing a device."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from test_zte_tpd_gestures import Touch, STACK, STUB, STOP, arm
from test_zte_tpd_dev_probe import redirect_local_calls

PDEV, ZTP, NAME, TASK = 0xb00000, 0xb10000, 0xb20000, 0xb30000
SERVICES = dict.fromkeys((
    "_printk", "__stack_chk_fail", "strcmp", "devm_kmalloc",
    "zte_touch_pdev_register", "of_find_property",
    "of_property_read_variable_u32_array", "__mutex_init", "proc_mkdir",
    "proc_create", "kobject_create_and_add", "sysfs_create_bin_file",
    "kobject_put", "tpd_clean_all_event", "ghost_check_reset", "ufp_mac_init",
    "tpd_workqueue_init", "zte_touch_deinit", "__init_swait_queue_head",
    "queue_delayed_work_on", "tpd_zlog_init",
), 0)


def write64(uc, addr, value):
    uc.mem_write(addr, struct.pack("<Q", value))


def read64(uc, addr):
    return struct.unpack("<Q", uc.mem_read(addr, 8))[0]


def cstring(uc, addr):
    data = bytearray()
    while len(data) < 256:
        byte = bytes(uc.mem_read(addr + len(data), 1))
        if byte == b"\0":
            return bytes(data).decode()
        data.extend(byte)
    raise AssertionError("Unterminated string")


class PropertyBoundary(Exception):
    pass


class PlatformProbe(Touch):
    functions = ("zte_touch_probe",)
    services = SERVICES
    extra_sections = ((".rodata", 0x1000000), (".codetag.alloc_tags", 0x2000000))

    def __init__(self, path):
        super().__init__(path)
        redirect_local_calls(self, path)
        self.uc.mem_map(PDEV, 0x40000)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, TASK)
        write64(self.uc, TASK + 0x710, 0x12345678)
        bases = {".text": 0x100000, ".bss": 0x200000, ".data": 0x300000,
                 ".rodata.str1.1": 0x400000, **dict(self.extra_sections)}
        with path.open("rb") as f:
            elf = ELFFile(f)
            table = elf.get_section_by_name(".symtab")
            self.globals = {}
            for name in ("tpd_cdev",):
                sym, = table.get_symbol_by_name(name)
                section = elf.get_section(sym["st_shndx"]).name
                self.globals[name] = bases[section] + sym["st_value"]

    def service(self, uc, pc, size, context):
        name = self.stubs[pc]
        a, b, c = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
        result = 0
        if name == "strcmp":
            x, y = cstring(uc, a), cstring(uc, b)
            result = (x > y) - (x < y)
        elif name == "devm_kmalloc":
            self.calls.append((name, a - PDEV, b, c & 0xffffffff))
            result = 0 if self.failure == "alloc" else ZTP
        elif name == "zte_touch_pdev_register":
            self.calls.append((name, read64(uc, self.globals["tpd_cdev"]) == ZTP))
            result = -5 if self.failure == "register" else 0
        elif name == "of_find_property":
            raise PropertyBoundary(cstring(uc, b))
        elif name == "__stack_chk_fail":
            raise AssertionError("Stack check failed")
        elif name != "_printk":
            raise AssertionError("Unexpected service " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run(self, present, name, failure, node=0):
        uc = self.uc
        self.calls, self.failure = [], failure
        uc.mem_write(PDEV, bytes(0x40000))
        uc.mem_write(NAME, name.encode() + b"\0")
        if name:
            write64(uc, PDEV, NAME)
        write64(uc, PDEV + 0x2f8, node)
        write64(uc, self.globals["tpd_cdev"], 0)
        start, _ = self.fn["zte_touch_probe"]
        for reg, value in ((arm.UC_ARM64_REG_X0, PDEV if present else 0),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, value)
        try:
            uc.emu_start(start, STOP, count=10000)
            if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
                raise AssertionError("Probe did not return")
            outcome = ("return", uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff)
        except PropertyBoundary as e:
            outcome = ("property", str(e))
        state = bytes(uc.mem_read(PDEV, 0x1000))
        # Only the driver-data pointer may differ in the platform device.
        pointer_offsets = [i for i in range(8, len(state) - 7, 8)
                           if struct.unpack_from("<Q", state, i)[0] == ZTP]
        return (outcome, self.calls[:],
                read64(uc, self.globals["tpd_cdev"]) == 0,
                pointer_offsets, state, bytes(uc.mem_read(ZTP, 0x2000)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = (PlatformProbe(path) for path in (a.stock, a.candidate))
    count = 0
    cases = [(True, name, failure) for name, failure in
             itertools.product(("", "zte_touch", "other"), ("alloc", "register", "none"))]
    # With no platform device, only the mocked allocation-failure path is safe to inspect.
    cases.append((False, "", "alloc"))
    for case in cases:
        old, new = stock.run(*case), candidate.run(*case)
        if old != new:
            raise AssertionError((case, old[:4], new[:4],
                [i for i, (x, y) in enumerate(zip(old[4], new[4])) if x != y][:16],
                [i for i, (x, y) in enumerate(zip(old[5], new[5])) if x != y][:16]))
        present, name, failure = case
        if failure == "alloc":
            assert old[0] == ("return", (-12) & 0xffffffff), (case, old[:4])
        else:
            assert old[0][0] == "property", (case, old[:4])
        count += 1
    print(json.dumps({"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                      "case_count": count, "passed": count, "match": True,
                      "differences": 0, "device_access": False,
                      "scope": "Probe entry, allocation failure and registration results through the first device-tree query. Kernel services are modeled."},
                     indent=2))


if __name__ == "__main__":
    main()
