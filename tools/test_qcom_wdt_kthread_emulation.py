#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare one modeled watchdog pet cycle in ARM64 emulation."""
import argparse
import hashlib
import json
from pathlib import Path
import random

from unicorn import UC_HOOK_CODE, arm64_const as arm
from test_soc_fan_emulation import Module, MEM, STUB, STACK, STOP, MASK

WD, OPS, NR_IRQS = MEM + 0x2000, MEM + 0x2500, MEM + 0x2600
PRESENT, ONLINE, JIFFIES = MEM + 0x2610, MEM + 0x2620, MEM + 0x2630
DESCS, RESET = MEM + 0x9000, STUB + 0x8000


class PetThread(Module):
    external_data = {"nr_irqs": NR_IRQS, "__cpu_present_mask": PRESENT,
                     "__cpu_online_mask": ONLINE, "jiffies": JIFFIES}

    def __init__(self, path):
        super().__init__(path, large_sections=True, extra_sections=(".ref.text",))
        self.names[RESET] = "reset_wdt"
        self.u32(RESET - 4, 0x7ad7108f)
        self.u32(RESET, 0xd65f03c0)
        self.uc.hook_add(UC_HOOK_CODE, self.service, begin=RESET, end=RESET + 3)

    def clock(self):
        self.tick += 100
        return self.tick

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name == "sched_setscheduler":
            self.events.append((name, b, self.read(c, 4)))
        elif name == "kthread_should_stop":
            self.stop_calls += 1
            result = int(self.stop_calls >= 3)
        elif name in ("init_wait_entry", "finish_wait", "__rcu_read_lock",
                      "__rcu_read_unlock", "_raw_spin_lock", "_raw_spin_unlock"):
            pass
        elif name == "prepare_to_wait_event":
            pass
        elif name == "schedule":
            if self.case["trigger"]:
                self.events.append((name,))
            if not self.read(WD + 0x120, 1):
                self.byte(WD + 0x120, 1)
            else:
                self.byte(WD + 0x121, 1)
        elif name == "_dev_err":
            assert self.case["trigger"]
            self.events.append((name, self.string(b).decode()))
            if sum(e[0] == "_dev_err" for e in self.events) == 3:
                self.stopped_on_trigger = True
                uc.emu_stop()
        elif name == "sched_clock":
            result = self.clock()
        elif name == "smp_call_function_single":
            assert c == WD and d == 1 and b == self.symbols["qcom_wdt_keep_alive_response"]
            self.events.append((name, a))
            mask = self.read(WD + 0x30, 4) | (1 << a)
            self.u32(WD + 0x30, mask)
            self.u64(WD + 0x238 + a * 8, self.clock())
        elif name == "__msecs_to_jiffies":
            result = (a + 3) // 4
        elif name == "reset_wdt":
            self.events.append((name, a == WD))
        elif name == "mod_timer":
            self.events.append((name, a == WD + 0xe0, b))
        elif name == "nr_ipi_get":
            result = self.case["ipi"]
        elif name == "irq_to_desc":
            result = self.descs.get(a, 0)
        elif name == "kstat_irqs_usr":
            result = self.case["counts"][a]
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def run(self, case):
        self.case, self.events, self.descs = case, [], {}
        self.tick, self.stop_calls = 100000000, 0
        self.stopped_on_trigger = False
        self.put(WD, bytes(0x800))
        self.put(DESCS, bytes(0x7000))
        self.u64(WD + 0x10, OPS)
        self.u64(OPS + 0x10, RESET)
        self.u32(WD + 0x18, 9360)
        self.byte(WD + 0x24, case["ping"])
        self.byte(WD + 0xd0, case["enabled"])
        self.byte(WD + 0xd1, case["user_pet"])
        self.byte(WD + 0x121, not case["user_pet"])
        self.byte(WD + 0x3b8, case["freeze"])
        self.u32(PRESENT, case["present"])
        self.u32(ONLINE, case["online"])
        self.u64(JIFFIES, 1000)
        self.u32(NR_IRQS, len(case["counts"]))
        self.u32(self.symbols["zte_trigger_wdt"], case["trigger"])
        self.byte(WD + 0x120, case.get("expired", 0))
        for i in range(32):
            self.u32(WD + 0x338 + i * 4, bool(case["idle"] & (1 << i)))
        for i, count in enumerate(case["counts"]):
            if i in case["missing"]:
                continue
            desc = DESCS + i * 0x200
            self.descs[i] = desc
            self.u64(desc + 0x1d8, 0xfeed)
        if case["trigger"]:
            self.uc.reg_write(arm.UC_ARM64_REG_X0, WD)
            self.uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
            self.uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0x3ff0)
            self.uc.emu_start(self.symbols["qcom_wdt_kthread"], STOP, count=100000)
            assert self.stopped_on_trigger
        else:
            self.invoke("qcom_wdt_kthread", WD)
            resets = [e for e in self.events if e[0] == "reset_wdt"]
            assert resets == ([("reset_wdt", True)] if case["enabled"] else [])
        fields = ((0x28, 8), (0x30, 4), (0x120, 1), (0x121, 1),
                  (0x130, 8), (0x138, 0x200), (0x338, 0x80))
        snapshot = [bytes(self.uc.mem_read(WD + off, size)).hex() for off, size in fields]
        snapshots = [(i, self.read(addr + 0x1d8, 8)) for i, addr in self.descs.items()]
        return self.events, snapshot, snapshots, self.stop_calls


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    stock, candidate = PetThread(a.stock), PetThread(a.candidate)
    rng = random.Random(61223)
    mismatches = []
    cases = 0
    for ping in (0, 1):
        for enabled in (0, 1):
            for user in (0, 1):
                for freeze in (0, 1):
                    for _ in range(4):
                        case = {"ping": ping, "enabled": enabled, "user_pet": user, "freeze": freeze, "trigger": 0,
                                "present": 0xff, "online": rng.randrange(1, 256),
                                "idle": rng.randrange(256), "ipi": rng.randrange(3),
                                "counts": [rng.randrange(1000) for _ in range(12)],
                                "missing": [i for i in range(12) if rng.randrange(6) == 0]}
                        x, y = stock.run(case), candidate.run(case)
                        if x != y:
                            mismatches.append({"case": cases, "stock": x, "candidate": y})
                        cases += 1
    for expired in (0, 1):
        case = {"ping": 0, "enabled": 1, "user_pet": 0, "freeze": 0, "trigger": 1,
                "expired": expired, "present": 1, "online": 1, "idle": 0,
                "ipi": 0, "counts": [0], "missing": []}
        x, y = stock.run(case), candidate.run(case)
        if x != y:
            mismatches.append({"case": cases, "stock": x, "candidate": y})
        cases += 1
    report = {"scope": "One modeled pet cycle or three trigger log iterations. No hardware or scheduler test.",
              "stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
              "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              "cases": cases, "mismatches": len(mismatches), "first_mismatches": mismatches[:2]}
    a.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k != "first_mismatches"}))
    if mismatches:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
