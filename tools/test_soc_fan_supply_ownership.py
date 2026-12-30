#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check regulator reference ownership in the candidate fan level path."""
import argparse
import hashlib
import json
from itertools import product
from unicorn import UC_HOOK_CODE
from pathlib import Path

from test_soc_fan_emulation import Module, MEM, MASK, STUB, arm


class SupplyModule(Module):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        if name in ("regulator_enable", "regulator_disable"):
            self.events.append((name,))
            if name == "regulator_enable":
                result = -5 if self.fail_enable else 0
                if not result:
                    self.references += 1
            else:
                assert self.references > 0, "Disabled a reference this consumer did not own"
                result = -5 if self.fail_disable else 0
                if not result:
                    self.references -= 1
            self.power = bool(self.other_users or self.references)
            uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)
            return
        super().service(uc, pc, size, ctx)

    def check_flag(self):
        assert self.references in (0, 1), self.references
        assert self.read(MEM + 0x2050, 1) == self.references
        assert self.power == bool(self.other_users or self.references)

    def set_level(self, level):
        result = self.invoke("fan_level_set", MEM + 0x3000, level) & 0xffffffff
        self.check_flag()
        return result

    def run_case(self, other, fail_enable, fail_disable, fail_apply, gpio):
        self.setup(dict(level=0, enabled=1, supply=1, power=other, gpio=gpio,
                        apply=-22 if fail_apply else 0, rpm=0))
        self.other_users, self.references = other, 0
        self.fail_enable, self.fail_disable = fail_enable, fail_disable
        self.events = []
        first = self.set_level(3)
        if fail_enable:
            assert first == (-5 & 0xffffffff)
            assert not any(e[0] == "pwm_apply" for e in self.events)
        elif fail_apply:
            assert first == (-22 & 0xffffffff)
            assert self.read(MEM + 0x3000, 1) == 0
            assert self.references == int(fail_disable)
        else:
            assert first == 0 and self.references == 1
            assert self.set_level(4) == 0
            assert self.references == 1
            if fail_disable:
                assert self.set_level(0) == (-5 & 0xffffffff)
                assert self.read(MEM + 0x3000, 1) == 0
                assert self.references == 1
        self.fail_enable = self.fail_disable = False
        self.case["apply"] = 0
        assert self.set_level(0) == 0
        assert self.references == 0
        assert self.power == bool(other)
        return 1


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    module = SupplyModule(a.candidate)
    module.names[STUB + 0x8000] = "pwm_apply"
    module.uc.hook_add(UC_HOOK_CODE, module.service, begin=STUB + 0x8000, end=STUB + 0x8000)
    module.u32(STUB + 0x7ffc, 0xddd097d0)
    module.u32(STUB + 0x8000, 0xd65f03c0)
    cases = sum(module.run_case(*case) for case in product(range(2), repeat=5))
    print(json.dumps({"candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                      "cases": cases, "passed": True,
                      "scope": "Consumer reference accounting, shared rail, PWM and injected failures with mocked services. Physical power and timing remain untested."}, indent=2))


if __name__ == "__main__":
    main()
