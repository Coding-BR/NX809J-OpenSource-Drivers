#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare game-mode restoration with mocked configuration calls."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_zte_tpd_buffer_copy import BufferCopy, MEM, STACK, STOP, arm
from test_zte_tpd_static_config import put

SYNA, TCM, HW = (MEM+n*0x1000 for n in (8, 9, 10))
SETTERS = ("syna_dev_set_tp_report_rate", "syna_dev_set_sensibility_level",
           "syna_dev_set_follow_hand_level", "syna_dev_set_stability_level")


class GameRecovery(BufferCopy):
    extra_stubs = (*SETTERS, "syna_tcm_set_dynamic_config", "__stack_chk_fail")

    def __init__(self, path):
        super().__init__(path, 0, "syna_recovery_game_mode_after_reset")

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z, w = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(4))
        if name == "_printk":
            result = 0
        elif name == "__stack_chk_fail":
            raise ValueError("Stack check failed")
        elif name == "syna_tcm_set_dynamic_config":
            self.calls.append((name, x, y & 255, z & 0xffff, w & 0xffffffff))
            result = self.result
        elif name in SETTERS:
            self.calls.append((name, x, y & 0xffffffff, z & 0xffffffff))
            result = self.result
        else:
            raise ValueError("Unexpected service " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run_case(self, case):
        uc = self.uc
        self.calls, self.result = [], case["result"]
        uc.mem_write(SYNA, bytes(0x3000))
        put(uc, SYNA, "<Q", TCM)
        put(uc, SYNA+0x270, "<Q", HW if case.get("hw_present", True) else 0)
        put(uc, HW+0xb8, "<iB", case["irq_id"], case["irq_enabled"])
        put(uc, TCM+0x20c, "<I", case["delay"])
        put(uc, SYNA+0x5dc, "<I", case["game"])
        put(uc, SYNA+0x5f8, "<IIII", 1, 2, 3, 4)
        for reg, value in ((arm.UC_ARM64_REG_X0, SYNA if case["present"] else 0),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK+0xfff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.start, STOP, count=5000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Recovery did not return")
        return uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = (GameRecovery(path) for path in (a.stock, a.candidate))
    count = failed = 0
    examples = []
    for present, irq_id, enabled, game, delay, result in itertools.product(
            (False, True), (-1, 0, 1), (0, 1, 2, 3), (0, 1, 2), (0, 37), (-5, 0, 1)):
        case = dict(present=present, irq_id=irq_id, irq_enabled=enabled, game=game, delay=delay, result=result)
        old, new = stock.run_case(case), candidate.run_case(case)
        count += 1
        if old != new:
            failed += 1
            if len(examples) < 5:
                examples.append(dict(case=case, stock=old, candidate=new))
    # Stock dereferences a null hardware pointer. Check the guarded candidate
    # separately, without executing the invalid stock path.
    safety_cases = 0
    for game, delay in itertools.product((0, 1), (0, 37)):
        case = dict(present=True, hw_present=False, irq_id=0, irq_enabled=0,
                    game=game, delay=delay, result=0)
        result, calls = candidate.run_case(case)
        expected = ([
            ("syna_tcm_set_dynamic_config", TCM, 213, 3, delay),
            (SETTERS[0], SYNA, 1, delay), (SETTERS[1], SYNA, 2, delay),
            (SETTERS[2], SYNA, 3, delay), (SETTERS[3], SYNA, 4, delay)
        ] if game else [(SETTERS[0], SYNA, 1, delay)])
        assert result == 0 and calls == expected
        safety_cases += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-failed, match=not failed, examples=examples,
                          null_hardware_safety_cases=safety_cases,
                          device_access=False, scope="Valid hardware objects and mocked configuration services. Null hardware is tested only on the candidate."),
                     indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
