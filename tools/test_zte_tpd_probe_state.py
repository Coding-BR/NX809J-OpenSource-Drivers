#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare selected probe state and callback identities in emulated ARM64."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from test_zte_tpd_dev_probe import Probe, CTX, PDEV, FRAME, WQ, TCM, DEVICE, arm
from test_zte_tpd_gestures import TEXT, BSS, DATA, STRINGS


class StateProbe(Probe):
    def __init__(self, path):
        super().__init__(path)
        bases = {".text": TEXT, ".bss": BSS, ".data": DATA, ".rodata.str1.1": STRINGS,
                 **dict(self.extra_sections)}
        self.names = {}
        with path.open("rb") as stream:
            elf = ELFFile(stream)
            for sym in elf.get_section_by_name(".symtab").iter_symbols():
                index = sym["st_shndx"]
                if isinstance(index, int):
                    section = elf.get_section(index).name
                    if section in bases:
                        self.names.setdefault(bases[section] + sym["st_value"], set()).add(sym.name)

    def service(self, uc, pc, size, ctx):
        name = self.stubs.get(pc)
        if name in ("devm_kmalloc", "__kmalloc_large_noprof", "alloc_workqueue"):
            a, b, c, d = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(4))
            if name == "devm_kmalloc":
                self.allocations.append((name, b, c))
            elif name == "__kmalloc_large_noprof":
                self.allocations.append((name, a, b))
            else:
                def string(address):
                    result = bytearray()
                    for offset in range(64):
                        value = uc.mem_read(address + offset, 1)[0]
                        if not value:
                            return bytes(result).hex()
                        result.append(value)
                    raise ValueError("Unterminated workqueue name")
                self.allocations.append((name, string(a), b, c, string(d)))
        super().service(uc, pc, size, ctx)
        if name == "zte_get_boot_mode":
            uc.reg_write(arm.UC_ARM64_REG_X0, self.boot_mode)
        if name == "completion_done":
            uc.reg_write(arm.UC_ARM64_REG_X0, self.done)

    def pointer(self, address, name):
        return self.stubs.get(address) == name or name in self.names.get(address, ())

    def check(self, failure, mode, done):
        self.boot_mode, self.done = mode, done
        self.allocations = []
        self.uc.mem_write(DEVICE, bytes(0x1000))
        result, calls = self.run(failure)
        uc = self.uc
        def u64(addr):
            return struct.unpack("<Q", uc.mem_read(addr, 8))[0]
        def u32(addr):
            return struct.unpack("<I", uc.mem_read(addr, 4))[0]
        def byte(addr):
            return uc.mem_read(addr, 1)[0]
        def cstr(addr):
            return bytes(uc.mem_read(addr, 64)).split(b"\0", 1)[0]
        state = {"result": result, "calls": calls, "allocations": self.allocations.copy()}
        if failure is None or failure in ("frame_alloc", "workqueue"):
            callbacks = ("syna_dev_connect", "syna_dev_disconnect", "syna_dev_set_up_app_fw",
                         "syna_dev_resume", "syna_dev_suspend")
            for off, name in zip(range(0x6a8, 0x6d0, 8), callbacks):
                if not self.pointer(u64(CTX + off), name):
                    raise ValueError(f"Incorrect callback {name}")
            for off, name in ((0xe08, "tpd_goodix_ts_resume"), (0xe10, "tpd_goodix_ts_suspend")):
                if not self.pointer(u64(DEVICE + off), name):
                    raise ValueError(f"Incorrect callback {name}")
            if not self.pointer(u64(CTX + 0x4b0), "zte_fops"):
                raise ValueError("Incorrect misc file operations")
            if cstr(u64(CTX + 0x4a8)) != b"input_agent":
                raise ValueError("Incorrect misc name")
            if not self.pointer(u64(CTX + 0x540), "syna_dev_helper_work"):
                raise ValueError("Incorrect helper work callback")
            state.update({
                "device": u64(CTX), "platform": u64(CTX + 8),
                "hardware": u64(CTX + 0x270), "frame": u64(CTX + 0x460),
                "misc_minor": u32(CTX + 0x4a0), "misc_parent": u64(CTX + 0x4c8),
                "work_data": u64(CTX + 0x528), "work_next": u64(CTX + 0x530),
                "work_prev": u64(CTX + 0x538), "queue": u64(CTX + 0x548),
                "power": u32(CTX + 0x57c), "gesture": byte(CTX + 0x581),
                "connected": byte(CTX + 0x582), "initialized": byte(CTX + 0x583),
                "report_rate": u32(CTX + 0x5f8), "low": u32(CTX + 0x5fc),
                "middle": u32(CTX + 0x600), "high": u32(CTX + 0x604),
                "rotation": u32(CTX + 0x60c), "boot_mode": u32(CTX + 0x618),
                "driver_data": u64(PDEV + 0xa8), "pm_context": u64(DEVICE + 0xdd8),
                "flag_001d": byte(DEVICE + 0x1d), "flag_0446": byte(DEVICE + 0x446),
                "complete_called": sum(c[0] == "complete" for c in calls),
            })
        return state


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = StateProbe(a.stock), StateProbe(a.candidate)
    cases = itertools.product((None, "no_platform_data", "managed", "device_alloc", "tcm_alloc",
        "tcm_null", "syna_tcm_config_timings", "misc_register", "syna_dev_connect",
        "syna_cdev_create", "syna_sysfs_create_dir", "frame_alloc", "workqueue"), (0, 7), (0, 1))
    failures, count = [], 0
    for case in cases:
        count += 1
        old, new = stock.check(*case), candidate.check(*case)
        if old != new:
            failures.append(dict(case=case, differing=[k for k in old if old[k] != new.get(k)]))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-len(failures), match=not failures,
                          failures=failures[:3], device_access=False,
                          scope="Selected probe fields, callback identities, boot modes and completion paths. Kernel services are mocked."), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
