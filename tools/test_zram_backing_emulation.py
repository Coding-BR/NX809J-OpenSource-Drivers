#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare ordinary ZRAM backing-device configuration paths with mocked services."""
import argparse
import hashlib
import json
from pathlib import Path

from unicorn import arm64_const as arm
from test_soc_fan_emulation import Module, MEM, MASK

ROOT = Path(__file__).resolve().parents[1]
LAYOUT = ROOT / "references/nx809j-zram-source-probe/layout.json"


class Backing(Module):
    def __init__(self, path, layout):
        self.layout = layout
        self.external_data = {"kmalloc_caches": MEM + 0x9000}
        super().__init__(path, large_sections=True, extra_sections=(
            ".rodata.str1.1", ".rodata.str1.8", ".rodata.cst8", ".bss"))
        self.u64(MEM + 0x9000, MEM + 0x9100)
        self.u64(MEM + 0x9000 + 8, MEM + 0x9100)

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name in ("down_write", "up_write"):
            assert a == MEM + 0x3000 + self.layout["init_lock"]
            self.events.append(name)
        elif name in ("_printk",):
            pass
        elif name in ("__kmalloc_cache_noprof", "__kmalloc_noprof", "kmalloc_trace"):
            self.events.append("allocate_name")
            result = 0 if self.case.get("name_oom") else MEM + 0x5000
        elif name in ("__kvmalloc_node_noprof", "kvmalloc_node", "__kmalloc_node_noprof"):
            self.events.append(("allocate_bitmap", a))
            # Linux kmalloc(0) returns ZERO_SIZE_PTR (16).
            result = 16 if a == 0 else (0 if self.case.get("bitmap_oom") else MEM + 0x6000)
        elif name in ("kfree", "kvfree"):
            label = {0: "null", MEM + 0x5000: "name", MEM + 0x6100: "old_bitmap",
                     MEM + 0x6000: "new_bitmap"}.get(a, hex(a))
            self.events.append((name, label))
        elif name in ("filp_open_block",):
            self.events.append(("open", self.string(a).decode(), b & 0xffffffff, c & 0xffffffff))
            result = -2 if self.case.get("open_error") else MEM + 0x4000
        elif name == "filp_close":
            self.events.append(("close", "old" if a == MEM + 0x4600 else "new"))
        elif name == "I_BDEV":
            assert a == MEM + 0x4400
            result = MEM + 0x4800
        elif name == "strnlen":
            result = min(len(self.string(a)), b)
        elif name in ("sized_strscpy", "strscpy"):
            data = self.string(b)
            limit = c & 0xffffffff
            assert limit > 0
            self.put(a, data[:limit - 1] + b"\0")
            result = len(data) if len(data) < limit else -7
        elif name in ("strlen",):
            result = len(self.string(a))
        elif name == "__stack_chk_fail":
            raise AssertionError("stack check failed")
        else:
            raise AssertionError(f"Unexpected service {name} ({a:#x}, {b:#x}, {c:#x}, {d:#x})")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def run_case(self, case):
        self.case, self.events = case, []
        l = self.layout
        # Clear all simulated objects and allocations between calls.
        self.put(MEM, bytes(0x8000))
        dev = MEM + 0x1000 + l["bd_device"]
        self.u64(MEM + 0x1000 + l["bd_disk"], MEM + 0x2000)
        self.u64(MEM + 0x2000 + l["private_data"], MEM + 0x3000)
        self.u64(MEM + 0x3000 + l["disk"], MEM + 0x2000)
        self.u64(MEM + 0x3000 + l["disksize"], 4096 if case.get("initialized") else 0)
        if case.get("old"):
            for field, ptr in (("backing_dev", MEM + 0x4600), ("bdev", MEM + 0x4700),
                               ("bitmap", MEM + 0x6100), ("nr_pages", 17)):
                self.u64(MEM + 0x3000 + l[field], ptr)
        self.u64(MEM + 0x4000 + l["f_mapping"], MEM + 0x4200)
        self.u64(MEM + 0x4200 + l["host"], MEM + 0x4400)
        self.put(MEM + 0x4400 + l["i_mode"], (0o100600 if case.get("regular") else 0o060600).to_bytes(2, "little"))
        self.u64(MEM + 0x4400 + l["i_size"], case.get("size", 4096 * 10))
        data = case.get("path", "/dev/block/test\n").encode()
        self.put(MEM + 0x7000, data + b"\0")
        raw = self.invoke("backing_dev_store", dev, 0, MEM + 0x7000, len(data))
        ret = raw if raw < (1 << 63) else raw - (1 << 64)
        state = {}
        for field, labels in (
            ("backing_dev", {0: None, MEM + 0x4000: "new", MEM + 0x4600: "old"}),
            ("bdev", {0: None, MEM + 0x4800: "new", MEM + 0x4700: "old"}),
            ("bitmap", {0: None, 16: "zero_size_ptr", MEM + 0x6000: "new", MEM + 0x6100: "old"})):
            value = self.read(MEM + 0x3000 + l[field], 8)
            state[field] = labels.get(value, hex(value))
        state["nr_pages"] = self.read(MEM + 0x3000 + l["nr_pages"], 8)
        return {"return": ret, "state": state, "events": self.events}


CASES = {
    "new": {}, "without_newline": {"path": "/dev/block/test"},
    "replace": {"old": True}, "initialized": {"initialized": True, "old": True},
    "name_oom": {"name_oom": True}, "open_error": {"open_error": True, "old": True},
    "regular_file": {"regular": True, "old": True}, "zero_size": {"size": 0, "old": True},
    "bitmap_oom": {"bitmap_oom": True, "old": True},
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    layout = json.loads(LAYOUT.read_text())["values"]
    stock, candidate = (Backing(path, layout) for path in (args.stock, args.candidate))
    results = {}
    for name, case in CASES.items():
        old, new = stock.run_case(case), candidate.run_case(case)
        results[name] = {"equal": old == new, "stock": old, "candidate": new}
    assert results["new"]["candidate"]["state"]["nr_pages"] == 10
    assert results["replace"]["candidate"]["state"]["backing_dev"] == "new"
    for name, error in (("initialized", -16), ("name_oom", -12), ("open_error", -2),
                        ("regular_file", -15), ("zero_size", -22), ("bitmap_oom", -12)):
        assert results[name]["candidate"]["return"] == error, name
    report = {"scope": "Offline ARM64 emulation of backing_dev_store with mocked kernel services",
              "stock_sha256": digest(args.stock), "candidate_sha256": digest(args.candidate),
              "layout_sha256": digest(LAYOUT), "matching_cases": sum(x["equal"] for x in results.values()),
              "total_cases": len(results), "cases": results, "device_tested": False}
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(f'{report["matching_cases"]}/{report["total_cases"]} cases match; {args.output}')


if __name__ == "__main__":
    main()
