#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare predicted-reading state and charger-mode forwarding on ARM64."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import re
from test_zte_tpd_static_config import StaticConfig, TCM, TRANSPORT, put
from test_zte_tpd_buffer_copy import arm, STACK, STOP


def string(uc, addr):
    out = bytearray()
    for n in range(256):
        b = bytes(uc.mem_read(addr+n, 1))[0]
        if not b:
            return out.decode("ascii")
        out.append(b)
    raise ValueError("Unterminated string")


class Operation(StaticConfig):
    extra_stubs = StaticConfig.extra_stubs + ("syna_tcm_set_dynamic_config",)

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        regs = [uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(5)]
        if name == "_printk":
            fmt, fn = (string(uc, r) for r in regs[:2])
            args = []
            for i, spec in enumerate(re.findall(r"%[0-9]*[sdx]", fmt)[1:], 2):
                args.append(string(uc, regs[i]) if spec.endswith("s") else regs[i] & 0xffffffff)
            self.calls.append((name, fmt, fn, args))
            uc.reg_write(arm.UC_ARM64_REG_X0, 0)
        elif name == "syna_tcm_set_dynamic_config":
            self.calls.append((name, regs[0], regs[1] & 255, regs[2] & 65535, regs[3] & 0xffffffff))
            uc.reg_write(arm.UC_ARM64_REG_X0, self.result & 0xffffffffffffffff)
        else:
            super().service(uc, pc, size, ctx)

    def run_op(self, present, value, delay, result, child):
        uc = self.uc
        self.calls, self.trapped, self.result = [], False, result
        uc.mem_write(TCM, bytes([0xa5]) * 0x400)
        put(uc, TCM, "<Q", TRANSPORT if child else 0)
        for reg, val in ((arm.UC_ARM64_REG_X0, TCM if present else 0),
                         (arm.UC_ARM64_REG_X1, value & 0xffffffff),
                         (arm.UC_ARM64_REG_X2, delay), (arm.UC_ARM64_REG_X30, STOP),
                         (arm.UC_ARM64_REG_SP, STACK + 0xfff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.start, STOP, count=10000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Operation did not return")
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                bytes(uc.mem_read(TCM, 0x400)).hex())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    failures, counts = [], {}
    for symbol, cases in (
        ("syna_tcm_enable_predict_reading", itertools.product((False, True), (0, 1, 2, 255), (0,), (0,), (False, True))),
        ("syna_dev_set_charger_mode", itertools.product((False, True), (-1, 0, 1, 65535, 65536),
                                                       (0, 10, 0xffffffff), (-5, 0, 1, 100), (False, True)))):
        path = a.candidate
        old, new = Operation(a.stock, symbol), Operation(path, symbol)
        count = 0
        for case in cases:
            x, y = old.run_op(*case), new.run_op(*case)
            count += 1
            if x != y:
                if len(failures) < 5:
                    failures.append(dict(symbol=symbol, case=case, stock=x[:2], candidate=y[:2]))
        counts[symbol] = count
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=sum(counts.values()), passed=sum(counts.values()) if not failures else None,
                          match=not failures, failures=failures, counts=counts, device_access=False,
                          scope="Mocked logging and dynamic configuration, state and return values"), indent=2))
    if failures:
        raise SystemExit(1)

if __name__ == "__main__":
    main()
