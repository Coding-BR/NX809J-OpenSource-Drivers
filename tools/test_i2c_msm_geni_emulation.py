#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare selected I2C GENI paths with mocked logging, completion and MMIO.

This is a bounded offline test. GSI and timeout recovery are outside its scope.
"""
import argparse
import hashlib
import json
from pathlib import Path

from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE, arm64_const as arm
from test_soc_fan_emulation import Module, MEM, MASK

GI = MEM + 0x1000
DEV = MEM + 0x4000
REG = MEM + 0x5000
LOG = MEM + 0x8000
IOS = 0x908
MODE = 0x2378
SHARED = 0x237d
CFG_SENT = 0x22f8


class GeniI2c(Module):
    def __init__(self, path):
        super().__init__(path, large_sections=True)
        for name in ("i2c_trace_log", "geni_i2c_se_dump_dbg_regs"):
            addr = self.symbols[name]
            self.uc.hook_add(UC_HOOK_CODE, self.internal_stub, begin=addr, end=addr)
        self.uc.hook_add(UC_HOOK_MEM_WRITE, self.register_write, begin=REG, end=REG + 0xfff)

    def internal_stub(self, uc, pc, size, ctx):
        if pc == self.symbols["geni_i2c_se_dump_dbg_regs"]:
            self.events.append(["dump_registers"])
        else:
            self.logs.append("i2c_trace_log")
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def register_write(self, uc, access, addr, size, value, ctx):
        self.events.append(["register_write", addr - REG, size, value])

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        if name == "wait_for_completion_timeout":
            self.events.append([name, self.x(0) - GI, self.x(1)])
            self.u32(REG + IOS, self.case["after"])
            result = 1
        elif name in ("log_read_mmio", "log_post_read_mmio", "log_write_mmio", "log_post_write_mmio"):
            result = 0
        elif name in ("ipc_log_string", "_printk", "_dev_err"):
            self.logs.append(name)
            result = 0
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def run(self, case):
        self.case, self.events, self.logs = case, [], []
        self.put(GI, bytes(0x3000))
        self.put(DEV, bytes(0x100))
        self.put(REG, bytes(0x1000))
        self.u64(GI, DEV if case["device"] else 0)
        self.u64(GI + 8, REG)
        self.u64(GI + 0x1360, REG)
        self.u64(GI + 0x13e8, LOG if case["logging"] else 0)
        self.u64(DEV + 0x98, GI)
        self.u32(GI + MODE, case["mode"])
        self.byte(GI + SHARED, case["shared"])
        self.u32(GI + CFG_SENT, 1)
        self.u32(REG + IOS, case["before"])
        if case["function"] == "resume":
            ret = self.invoke("geni_i2c_hib_resume_noirq", DEV)
        else:
            ret = self.invoke("geni_i2c_stop_on_bus", GI)
        return {
            # The compiler may discard the static stop function’s return value
            # when all callers ignore it. Only resume has a meaningful return here.
            "return_u32": (ret & 0xffffffff) if case["function"] == "resume" else None,
            "error_field": self.read(GI + 0x18, 4),
            "state_sha256": hashlib.sha256(self.uc.mem_read(GI, 0x3000)).hexdigest(),
            "mode": self.read(GI + MODE, 4),
            "cfg_sent": self.read(GI + CFG_SENT, 4),
            "registers_sha256": hashlib.sha256(self.uc.mem_read(REG, 0x1000)).hexdigest(),
            "events": self.events,
            "log_calls": self.logs,
        }


def cases():
    for logging in (False, True):
        yield dict(function="resume", logging=logging, device=True, mode=1,
                   shared=0, before=3, after=3)
        for shared, before, after in ((1, 0, 0), (1, 3, 3), (0, 3, 3),
                                      (0, 0, 3), (0, 1, 3), (0, 1, 1)):
            yield dict(function="stop", logging=logging, device=True, mode=0,
                       shared=shared, before=before, after=after)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = GeniI2c(args.stock), GeniI2c(args.candidate)
    results = []
    for case in cases():
        left, right = stock.run(case), candidate.run(case)
        for observed in (left, right):
            if case["function"] == "resume":
                assert observed["return_u32"] == 0 and observed["mode"] == 0
            elif case["shared"]:
                assert observed["cfg_sent"] == 0 and not observed["events"]
            elif case["before"] == 3:
                assert not observed["events"] and observed["cfg_sent"] == 1
            else:
                names = [event[0] for event in observed["events"]]
                assert names[:2] == ["register_write", "wait_for_completion_timeout"]
                assert ("dump_registers" in names) == (case["after"] != 3)
        results.append({"case": case, "stock": left, "candidate": right,
                        "match": left == right})
    report = {"stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
              "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
              "scope": "resume and non-GSI stop with successful completion only",
              "device_test": False, "cases": results,
              "all_match": all(row["match"] for row in results)}
    print(json.dumps(report, indent=2, sort_keys=True))
    if not report["all_match"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
