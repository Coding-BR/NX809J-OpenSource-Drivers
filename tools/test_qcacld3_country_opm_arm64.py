#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare country-command routing using synthetic inputs and mocked services."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path

from test_qcacld3_mac_arm64 import Emulator, MEM, STACK, STOP, MASK, arm

SERVICES = {"__osif_psoc_sync_op_start", "__osif_psoc_sync_op_stop",
            "strlen", "strnchr", "qdf_trace_msg", "hdd_set_power_config",
            "hdd_reg_set_country", "__stack_chk_fail"}


class CountryEmulator(Emulator):
    def __init__(self, path):
        super().__init__(path, function="drv_cmd_country", helpers=(), services=SERVICES)

    def hook(self, uc, pc, size, _):
        if any(lo <= pc < hi for lo, hi in self.ranges) or pc == STOP:
            return
        name = self.names.get(pc)
        a, b, c = (self.x(i) for i in range(3))
        result = 0
        if name == "__osif_psoc_sync_op_start":
            self.events.append(["start"])
            result = self.case[1]
            if not result:
                self.u64(b, MEM + 0x7000)
        elif name == "__osif_psoc_sync_op_stop":
            self.events.append(["stop", a == MEM + 0x7000])
        elif name == "strlen":
            result = len(self.string(a))
        elif name == "strnchr":
            data = self.string(a)[:b]
            pos = data.find(bytes([c & 255]))
            result = 0 if pos < 0 else a + pos
        elif name == "hdd_set_power_config":
            self.events.append(["power", a == MEM + 0x2000, b == MEM + 0x3000,
                                self.read(c, 4)])
            result = self.case[2]
        elif name == "hdd_reg_set_country":
            self.events.append(["country", a == MEM + 0x2000, self.string(b).decode()])
            result = -5
        elif name == "qdf_trace_msg":
            pass
        elif name == "__stack_chk_fail":
            raise AssertionError("Stack canary failure")
        else:
            raise ValueError(f"Unexpected service {name} at {pc:x}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def run_case(self, case):
        self.case, self.events = case, []
        self.put(MEM, bytes(0x10000))
        self.put(STACK, bytes(0x4000))
        self.u64(MEM + 0x8000 + 0x710, 0x123456789abcdef0)
        self.u64(MEM + 0x2000 + 0x18, MEM + 0x4000)
        self.u64(MEM + 0x4000 + 0x1e8, MEM + 0x5000)
        self.u64(MEM + 0x1000, MEM + 0x3000)
        self.put(MEM + 0x6000, case[0].encode() + b"\0")
        for reg, value in ((arm.UC_ARM64_REG_X0, MEM + 0x1000),
                           (arm.UC_ARM64_REG_X1, MEM + 0x2000),
                           (arm.UC_ARM64_REG_X2, MEM + 0x6000),
                           (arm.UC_ARM64_REG_X3, len(case[0])),
                           (arm.UC_ARM64_REG_X30, STOP),
                           (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            self.uc.reg_write(reg, value)
        self.uc.emu_start(self.start, STOP, count=50000)
        assert self.uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        status = self.x(0) & 0xffffffff
        return {"status": status if status < 0x80000000 else status - 0x100000000,
                "events": self.events}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    args = parser.parse_args()
    cases = {"country": ("COUNTRY US", 0, 0), "spaces": ("COUNTRY   BR", 0, 0),
             "power_off": ("COUNTRY P0", 0, 0), "power_on": ("COUNTRY P1", 0, 0),
             "power_error": ("COUNTRY P1", 0, -22), "other": ("COUNTRY P2", 0, 0),
             "suffix": ("COUNTRY P1extra", 0, 0), "empty": ("COUNTRY ", 0, 0),
             "short": ("COUNTRY U", 0, 0), "no_space": ("COUNTRY", 0, 0),
             "sync_error": ("COUNTRY US", -16, 0)}
    stock, candidate = CountryEmulator(args.stock), CountryEmulator(args.candidate)
    results = {name: {"stock": stock.run_case(case), "candidate": candidate.run_case(case)}
               for name, case in cases.items()}
    def digest(path):
        with path.open("rb") as stream:
            return file_digest(stream, "sha256").hexdigest()
    print(json.dumps({"scope": "Country command only, with mocked synchronization and power services.",
                      "stock_sha256": digest(args.stock), "candidate_sha256": digest(args.candidate),
                      "cases": results, "mismatching_cases": [n for n, r in results.items()
                                                            if r["stock"] != r["candidate"]]}, indent=2))


if __name__ == "__main__":
    main()
