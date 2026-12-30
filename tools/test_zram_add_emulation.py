#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare ordinary ZRAM device creation with mocked kernel services."""
import argparse
import hashlib
import json
from pathlib import Path

from unicorn import arm64_const as arm
from test_soc_fan_emulation import Module, MEM, MASK
from test_zram_backing_emulation import LAYOUT


class Creator(Module):
    def __init__(self, path, layout):
        self.layout = layout
        self.external_data = {"kmalloc_caches": MEM + 0x9000}
        super().__init__(path, large_sections=True, extra_sections=(
            ".rodata.str1.1", ".rodata.str1.8", ".rodata.cst8", ".bss"))
        self.u64(MEM + 0x9000 + 72, MEM + 0x9100)
        self.u32(self.symbols["zram_major"], 240)

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name == "memcpy":
            self.put(a, bytes(uc.mem_read(b, c)))
            result = a
        elif name in ("__kmalloc_cache_noprof", "__kmalloc_noprof"):
            self.events.append("allocate_zram")
            result = 0 if self.case.get("oom") else MEM + 0x3000
        elif name == "is_qpace_dev_available":
            self.events.append("qpace_available")
            result = int(self.case.get("qpace", True))
        elif name == "idr_alloc":
            self.events.append("allocate_id")
            result = -28 if self.case.get("id_error") else self.case.get("id", 0)
        elif name == "__init_rwsem":
            self.events.append("init_rwsem")
        elif name == "__blk_alloc_disk":
            l = self.layout
            self.limits = {key: self.read(a + l[key], 4) for key in (
                "logical_block_size", "physical_block_size", "io_min", "io_opt",
                "max_hw_discard_sectors", "max_write_zeroes_sectors", "features")}
            self.events.append("allocate_disk")
            result = -12 if self.case.get("disk_error") else MEM + 0x4000
        elif name == "snprintf":
            data = f"zram{d & 0xffffffff}".encode()
            self.put(a, data[:b - 1] + b"\0")
            result = len(data)
        elif name == "set_capacity":
            self.events.append(("capacity", b))
        elif name == "device_add_disk":
            self.events.append("add_disk")
            result = -5 if self.case.get("add_error") else 0
        elif name == "put_disk":
            self.events.append("put_disk")
        elif name == "idr_remove":
            self.events.append(("remove_id", b & 0xffffffff))
        elif name == "kfree":
            self.events.append("free_null" if a == 0 else "free_zram")
        elif name in ("_printk",):
            pass
        elif name == "__stack_chk_fail":
            raise AssertionError("stack check failed")
        else:
            raise AssertionError(f"Unexpected service {name} ({a:#x}, {b:#x}, {c:#x}, {d:#x})")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def run_case(self, case):
        self.case, self.events, self.limits = case, [], None
        self.put(MEM + 0x3000, bytes(0x1000))
        self.put(MEM + 0x4000, bytes(0x1000))
        raw = self.invoke("zram_add")
        ret = raw & 0xffffffff
        if ret >= (1 << 31):
            ret -= 1 << 32
        l = self.layout
        state = None
        if ret >= 0:
            disk, zram = MEM + 0x4000, MEM + 0x3000
            alg = self.read(zram + l["comp_algs"], 8)
            state = {
                "qpace": self.read(zram + l["qpace"], 1),
                "major": self.read(disk + l["major"], 4),
                "first_minor": self.read(disk + l["first_minor"], 4),
                "minors": self.read(disk + l["minors"], 4),
                "flags": self.read(disk + l["flags"], 4),
                "name": self.string(disk + l["disk_name"]).decode(),
                "private_data_ok": self.read(disk + l["private_data"], 8) == zram,
                "fops_ok": self.read(disk + l["fops"], 8) == self.symbols["zram_devops"],
                "algorithm": self.string(alg).decode() if alg else None,
            }
        return {"return": ret, "state": state, "limits": self.limits, "events": self.events}


SEQUENCES = {
    "qpace_available_then_second": [{"id": 0}, {"id": 1}],
    "no_qpace": [{"qpace": False}, {"qpace": True, "id": 1}],
    "allocation_failure": [{"oom": True}],
    "id_failure": [{"id_error": True}],
    "disk_failure": [{"disk_error": True}],
    "add_failure": [{"add_error": True}],
}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    layout = json.loads(LAYOUT.read_text())["values"]
    results = {}
    for name, sequence in SEQUENCES.items():
        stock, candidate = (Creator(path, layout) for path in (args.stock, args.candidate))
        old = [stock.run_case(case) for case in sequence]
        new = [candidate.run_case(case) for case in sequence]
        results[name] = {"equal": old == new, "stock": old, "candidate": new}
    assert results["qpace_available_then_second"]["candidate"][0]["state"]["qpace"] == 0
    assert results["qpace_available_then_second"]["candidate"][1]["state"]["qpace"] == 0
    for name, error in (("allocation_failure", -12), ("id_failure", -28),
                        ("disk_failure", -12), ("add_failure", -5)):
        assert results[name]["candidate"][0]["return"] == error
    report = {"scope": "Offline ARM64 emulation of zram_add with mocked kernel services",
              "stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
              "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
              "layout_sha256": hashlib.sha256(LAYOUT.read_bytes()).hexdigest(),
              "matching_sequences": sum(x["equal"] for x in results.values()),
              "total_sequences": len(results), "sequences": results, "device_tested": False}
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(f'{report["matching_sequences"]}/{report["total_sequences"]} sequences match; {args.output}')


if __name__ == "__main__":
    main()
