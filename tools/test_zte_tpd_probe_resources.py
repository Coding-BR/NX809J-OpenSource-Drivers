#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare platform resource registration through the first touch reset."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from test_zte_tpd_probe_dt import ProbeDT, NODE
from test_zte_tpd_platform_probe import (
    PropertyBoundary, NAME, ZTP, cstring, read64, write64, arm,
)

PROC, TOUCH_PDEV, KOBJ = NAME + 0x4000, NAME + 0x5000, NAME + 0x6000


class ResourceProbe(ProbeDT):
    def __init__(self, path):
        super().__init__(path)
        bases = {".text": 0x100000, ".bss": 0x200000, ".data": 0x300000,
                 ".rodata.str1.1": 0x400000, **dict(self.extra_sections)}
        self.ops, self.proc_global = {}, None
        with path.open("rb") as f:
            elf = ELFFile(f)
            for sym in elf.get_section_by_name(".symtab").iter_symbols():
                index = sym["st_shndx"]
                if not isinstance(index, int):
                    continue
                section = elf.get_section(index).name
                if section not in bases:
                    continue
                addr = bases[section] + sym["st_value"]
                if sym.name.startswith("proc_ops_") or sym.name == "fwimage_attr":
                    self.ops.setdefault(addr, []).append(sym.name)
                if sym.name == "tpd_proc_dir":
                    self.proc_global = addr
        assert self.proc_global is not None

    def service(self, uc, pc, size, context):
        name = self.stubs[pc]
        a, b, c, d = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(4))
        result = 0
        if name == "zte_touch_pdev_register":
            self.calls.append((name, read64(uc, self.globals["tpd_cdev"]) == ZTP))
            if self.failure != "register":
                write64(uc, ZTP + 0xdd0, TOUCH_PDEV)
                write64(uc, ZTP + 0xea0, ZTP + 0x4000)
            else:
                result = -5
        elif name == "proc_mkdir":
            assert b == 0
            self.calls.append((name, cstring(uc, a)))
            result = 0 if self.proc_failure == "directory" else PROC
        elif name == "proc_create":
            key = cstring(uc, a)
            assert c == PROC, (key, hex(c))
            ops = self.ops.get(d, [])
            assert ops, (key, hex(d))
            self.calls.append((name, key, b, sorted(ops)))
            result = 0 if self.proc_failure in ("all", key) else PROC + 0x100
        elif name == "kobject_create_and_add":
            self.calls.append((name, cstring(uc, a), b - TOUCH_PDEV))
            result = 0 if self.kobj_failure == "create" else KOBJ
        elif name == "sysfs_create_bin_file":
            assert a == KOBJ
            ops = self.ops.get(b, [])
            assert "fwimage_attr" in ops, hex(b)
            self.calls.append((name, sorted(ops)))
            result = -5 if self.kobj_failure == "sysfs" else 0
        elif name == "kobject_put":
            assert a == KOBJ
            self.calls.append((name,))
        elif name == "tpd_clean_all_event":
            self.calls.append((name, read64(uc, self.proc_global) == PROC))
            raise PropertyBoundary("touch_reset")
        else:
            return super().service(uc, pc, size, context)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def check_resources(self, profile, registration, proc_failure, kobj_failure):
        self.profile, self.proc_failure, self.kobj_failure = profile, proc_failure, kobj_failure
        # The global starts empty in a fresh probe, including after directory failure.
        write64(self.uc, self.proc_global, 0)
        return self.run(True, "zte_touch", registration, NODE)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = (ResourceProbe(path) for path in (a.stock, a.candidate))
    count = entries = sysfs = exact = intentional = 0
    for case in itertools.product(("absent", "present", 7, 42), ("none", "register"),
                                  ("none", "directory", "all", "fw_test", "frame_data"),
                                  ("none", "create", "sysfs")):
        old, new = (model.check_resources(*case) for model in (stock, candidate))
        if old != new:
            # Stock retains the pointer after kobject_put on sysfs failure.
            # The candidate clears it to avoid using a released kobject in deinit.
            stock_state = bytearray(old[5])
            candidate_state = bytearray(new[5])
            old_ptr = struct.unpack_from("<Q", stock_state, 0xc50)[0]
            new_ptr = struct.unpack_from("<Q", candidate_state, 0xc50)[0]
            struct.pack_into("<Q", stock_state, 0xc50, 0)
            known = (case[1] == "none" and case[3] == "sysfs" and old_ptr == KOBJ
                     and new_ptr == 0 and old[:5] == new[:5] and stock_state == candidate_state
                     and any(event[0] == "kobject_put" for event in old[1]))
            if known:
                intentional += 1
            else:
                left, right = old[1], new[1]
                first = next(((x, y) for x, y in zip(left, right) if x != y), None)
                raise AssertionError((case, old[0], new[0], first, len(left), len(right),
                    [i for i, (x, y) in enumerate(zip(old[5], new[5])) if x != y][:20]))
        else:
            exact += 1
        assert old[0] == ("property", "touch_reset"), (case, old[:4])
        count += 1
        entries += sum(event[0] == "proc_create" for event in old[1])
        sysfs += sum(event[0] == "sysfs_create_bin_file" for event in old[1])
    print(json.dumps({"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                      "case_count": count, "passed": count, "match": intentional == 0,
                      "exact_matches": exact, "intentional_differences": intentional,
                      "unexpected_differences": 0,
                      "difference": "Candidate clears fw_kobj after failed sysfs creation and kobject_put; stock retains it.",
                      "proc_create_calls": entries, "sysfs_create_calls": sysfs, "device_access": False,
                      "scope": "Modeled proc entries, firmware sysfs setup and failure paths before touch reset."},
                     indent=2))


if __name__ == "__main__":
    main()
