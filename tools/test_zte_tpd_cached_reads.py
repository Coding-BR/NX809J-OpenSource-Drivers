#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare cached display rotation and finger-lock proc reads."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

import test_zte_tpd_level_reads as level
from test_zte_tpd_level_reads import Readers
from test_zte_tpd_gestures import arm

FIELDS = {"display_rotation_show": 0x10, "get_finger_lock_flag": 0x474}


class CachedReads(Readers):
    functions = tuple(FIELDS)

    def service(self, uc, pc, size, ctx):
        if self.stubs.get(pc) != "snprintf":
            return super().service(uc, pc, size, ctx)
        dest, limit, fmt, value = (self.x(i) for i in range(4))
        expected = b"display rotation: %d\n\0" if self.name == "display_rotation_show" else b"%u\n\0"
        assert bytes(uc.mem_read(fmt, len(expected))) == expected
        assert limit == (30 if self.name == "display_rotation_show" else 10)
        value &= 0xffffffff
        if self.name == "display_rotation_show" and value >= 2**31:
            value -= 2**32
        text = (expected[:-1] % value)
        uc.mem_write(dest, text[:limit-1] + b"\0")
        self.events.append(("snprintf", text))
        uc.reg_write(arm.UC_ARM64_REG_X0, len(text))

    def run_cached(self, name, value, count, offset):
        self.name = name
        return super().run(name, value, 0, False, count, offset)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    level.READERS.update({name: (field, 0x1ff0, 4) for name, field in FIELDS.items()})
    old, new = (CachedReads(path) for path in (a.stock, a.candidate))
    cases = 0
    for case in itertools.product(FIELDS, (0, 1, 90, 2**31, 2**32-1), (0, 1, 9, 30), (0, 1, 50)):
        x, y = old.run_cached(*case), new.run_cached(*case)
        if x != y:
            raise AssertionError((case, x[:4], y[:4]))
        if case[-1]:
            assert x[0] == 0 and not x[3]
        cases += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=cases, passed=cases, match=True, device_access=False,
                          scope="Cached rotation and finger-lock reads with modeled formatting and copies."), indent=2))


if __name__ == "__main__":
    main()
