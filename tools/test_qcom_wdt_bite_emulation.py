#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare watchdog bite reporting and operations with modeled kernel services."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import re

from unicorn import UC_HOOK_CODE, arm64_const as arm
from test_soc_fan_emulation import Module, MEM, STUB, STACK, STOP, MASK

WD = MEM + 0x2000
DEV = MEM + 0x2400
OPS = MEM + 0x2500
CHIP = MEM + 0x2600
ACTION = MEM + 0x2700
STRINGS = MEM + 0x2800
DESCS = MEM + 0x9000
NR_IRQS = MEM + 0x2900
OP_STUBS = (STUB + 0x8000, STUB + 0x8040, STUB + 0x8080)


class Watchdog(Module):
    external_data = {"nr_irqs": NR_IRQS}

    def __init__(self, path):
        super().__init__(path, large_sections=True)
        for addr, name, cfi in zip(OP_STUBS, ("show", "bite", "reset"),
                                   (0x7ad7108f, 0xcbfccee5, 0x7ad7108f)):
            self.names[addr] = name
            self.u32(addr - 4, cfi)
            self.u32(addr, 0xd65f03c0)
        self.uc.hook_add(UC_HOOK_CODE, self.service, begin=OP_STUBS[0], end=OP_STUBS[-1] + 3)

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b = self.x(0), self.x(1)
        result = 0
        if name == "nr_ipi_get":
            result = self.case["ipi"]
        elif name == "sched_clock":
            result = self.case["now"]
        elif name in ("__rcu_read_lock", "__rcu_read_unlock"):
            pass
        elif name == "irq_to_desc":
            result = self.descs.get(a, 0)
        elif name == "kstat_irqs_usr":
            result = self.case["counts"][a]
        elif name in ("_printk", "_dev_err"):
            fmt = self.string(a if name == "_printk" else b)
            conversions = re.findall(rb"%(?:%|llu|lld|lu|ld|[dxspu])", fmt)
            if b"%" in re.sub(rb"%(?:%|llu|lld|lu|ld|[dxspu])", b"", fmt):
                raise AssertionError(f"Unsupported format {fmt!r}")
            args = []
            idx = 1 if name == "_printk" else 2
            for conv in conversions:
                if conv == b"%%":
                    continue
                value = self.x(idx)
                idx += 1
                if conv == b"%s":
                    value = self.string(value) if value else None
                elif conv not in (b"%llu", b"%lld", b"%lu", b"%ld", b"%p"):
                    value &= 0xffffffff
                args.append(value)
            self.events.append((name, fmt.decode(), tuple(
                v.decode(errors="replace") if isinstance(v, bytes) else v for v in args)))
        elif name in ("show", "bite", "reset"):
            if name == "bite":
                self.events.append((name, a & 0xffffffff, b == WD))
            else:
                self.events.append((name, a == WD))
        elif name == "__const_udelay":
            self.events.append((name, a & 0xffffffff))
            self.stopped_at_delay = True
            uc.emu_stop()
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def run(self, case):
        self.case, self.events, self.descs = case, [], {}
        self.stopped_at_delay = False
        self.put(WD, bytes(0x800))
        self.put(DESCS, bytes(0x7000))
        self.put(STRINGS, b"test-chip\0test-action\0")
        self.u64(CHIP, 0 if case["null_names"] else STRINGS)
        self.u64(ACTION, 0 if case["null_names"] else STRINGS + 10)
        self.u64(self.symbols["wdog_data"], WD if case["active"] else 0)
        self.u64(WD + 8, DEV)
        self.u64(WD + 0x10, OPS)
        self.u64(WD + 0x28, case["last"])
        for offset, addr in zip((0x28, 0x8, 0x10), OP_STUBS):
            self.u64(OPS + offset, addr)
        self.u32(NR_IRQS, len(case["counts"]))
        for i, (count, old) in enumerate(zip(case["counts"], case["previous"])):
            if i in case["missing"]:
                continue
            desc = DESCS + i * 0x200
            self.descs[i] = desc
            self.u64(desc + 0x48, ACTION if i % 3 else 0)
            self.u64(desc + 0x78, CHIP if i % 4 else 0)
            self.u64(desc + 0x1d8, old)
        self.uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        self.uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
        self.uc.emu_start(self.symbols["qcom_wdt_trigger_bite"], STOP, count=100000)
        pc = self.uc.reg_read(arm.UC_ARM64_REG_PC)
        if not self.stopped_at_delay and pc != STOP:
            raise AssertionError(f"Unexpected stop at {pc:#x}")
        ops = [event[0] for event in self.events if event[0] in ("show", "bite", "reset")]
        assert ops == (["show", "bite", "reset"] if case["active"] else [])
        return self.stopped_at_delay, self.events


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    stock, candidate = Watchdog(a.stock), Watchdog(a.candidate)
    rng = random.Random(809)
    cases = []
    for active in (False, True):
        for n in (1, 2, 5, 8, 16, 32, 48):
            for mode in range(12):
                old = [rng.randrange(1000) for _ in range(n)]
                if mode == 0:
                    counts = old[:]
                elif mode == 1:
                    counts = [(x + 1) & 0xffffffff for x in old]
                elif mode == 2:
                    counts = [x + 7 for x in old]
                elif mode == 3:
                    counts = [max(0, x - 1) for x in old]
                elif mode == 4:
                    counts = [x + 5 for x in old]
                else:
                    counts = [(x + rng.randrange(64)) & 0xffffffff for x in old]
                cases.append({"active": active, "null_names": mode % 4 == 0,
                              "ipi": min(2, n - 1), "now": 3456789000,
                              "last": 1234567000, "counts": counts, "previous": old,
                              "missing": [i for i in range(n) if rng.randrange(8) == 0]})
    mismatches = []
    for i, case in enumerate(cases):
        x, y = stock.run(case), candidate.run(case)
        if x != y:
            mismatches.append({"case": i, "stock": x, "candidate": y})
    report = {"scope": "Bite reporting and hardware operations modeled up to the first delay. No device test.",
              "stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
              "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              "cases": len(cases), "mismatches": len(mismatches), "first_mismatches": mismatches[:2]}
    a.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k != "first_mismatches"}))
    if mismatches:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
