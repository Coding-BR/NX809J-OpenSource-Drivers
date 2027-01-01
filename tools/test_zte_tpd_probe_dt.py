#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare platform device-tree configuration and mutex initialization order."""
import argparse
import hashlib
import json
from pathlib import Path

from test_zte_tpd_platform_probe import (
    PlatformProbe, PropertyBoundary, NAME, ZTP, cstring, arm,
)
import struct

NODE = NAME + 0x1000
PROPERTY = NAME + 0x3000
VALUES = (0, 1, 25, 255, 256, 65535, 65536, 0x7fffffff, 0xffffffff)


def property_value(profile, name):
    if profile == "absent":
        return None
    if profile in ("zero", "maximum", "present"):
        return {"zero": 0, "maximum": 0xffffffff, "present": 0x12345678}[profile]
    digest = hashlib.sha256(f"{profile}:{name}".encode()).digest()
    return None if digest[0] & 1 else VALUES[digest[1] % len(VALUES)]


class ProbeDT(PlatformProbe):
    def service(self, uc, pc, size, context):
        name = self.stubs[pc]
        if name == "__mutex_init":
            a = uc.reg_read(arm.UC_ARM64_REG_X0)
            assert ZTP <= a < ZTP + 0x1008
            self.calls.append((name, a - ZTP))
            uc.reg_write(arm.UC_ARM64_REG_X0, 0)
            return
        if name == "proc_mkdir":
            a, b = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(2))
            assert b == 0
            raise PropertyBoundary(cstring(uc, a))
        if name not in ("of_find_property", "of_property_read_variable_u32_array"):
            return super().service(uc, pc, size, context)
        a, b, c, d, e = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(5))
        assert a == NODE, (name, hex(a))
        key = cstring(uc, b)
        value = property_value(self.profile, key)
        self.calls.append((name, key, value))
        if name == "of_find_property":
            assert c == 0
            result = PROPERTY if value is not None else 0
        else:
            assert d == 1 and e == 0
            if value is None:
                result = -22
            else:
                uc.mem_write(c, struct.pack("<I", value))
                result = 0
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def check(self, profile, failure):
        self.profile = profile
        return self.run(True, "zte_touch", failure, NODE)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = (ProbeDT(path) for path in (a.stock, a.candidate))
    count, queries, mutexes = 0, 0, 0
    for profile in ("absent", "zero", "maximum", "present", *range(128)):
        for failure in ("none", "register"):
            old, new = (model.check(profile, failure) for model in (stock, candidate))
            if old != new:
                raise AssertionError((profile, failure, old[:4], new[:4],
                    [i for i, (x, y) in enumerate(zip(old[4], new[4])) if x != y][:20],
                    [i for i, (x, y) in enumerate(zip(old[5], new[5])) if x != y][:20]))
            assert old[0] == ("property", "touchscreen"), (profile, old[:4])
            count += 1
            queries += sum(event[0].startswith("of_") for event in old[1])
            mutexes += sum(event[0] == "__mutex_init" for event in old[1])
    print(json.dumps({"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                      "case_count": count, "passed": count, "match": True,
                      "property_queries": queries, "mutex_initializations": mutexes, "device_access": False,
                      "scope": "Device-tree reads, resulting state and mutex order through proc directory creation. Kernel services are modeled."},
                     indent=2))


if __name__ == "__main__":
    main()
