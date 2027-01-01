#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare touch initialization after resource registration."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_probe_resources import ResourceProbe
from test_zte_tpd_platform_probe import ZTP, write64, arm
from test_zte_tpd_probe_dt import NODE
from test_zte_tpd_gestures import TICKS


class TailProbe(ResourceProbe):
    functions = ("zte_touch_probe", "tpd_zlog_init")

    def service(self, uc, pc, size, context):
        name = self.stubs[pc]
        result = 0
        if name in ("tpd_clean_all_event", "ghost_check_reset", "ufp_mac_init",
                    "tpd_workqueue_init", "zte_touch_deinit"):
            self.calls.append((name,))
            if name == "ufp_mac_init" and self.ufp_fail:
                result = -12
            if name == "tpd_workqueue_init" and self.wq_fail:
                result = -12
            if name == "tpd_workqueue_init" and not self.wq_fail:
                write64(uc, ZTP + 0x4b0, ZTP + 0x5000)
                write64(uc, ZTP + 0x4b8, ZTP + 0x6000)
        elif name == "tpd_zlog_init":
            # Execute the compiled function. Stock inlines the same code in probe.
            uc.reg_write(arm.UC_ARM64_REG_PC, self.fn[name][0])
            return
        elif name == "__init_swait_queue_head":
            a = uc.reg_read(arm.UC_ARM64_REG_X0)
            assert ZTP <= a < ZTP + 0x1008
            self.calls.append((name, a - ZTP))
        elif name == "queue_delayed_work_on":
            a, b, c, d = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(4))
            self.calls.append((name, a, b - ZTP, c - ZTP, d))
            result = 1
        else:
            return super().service(uc, pc, size, context)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def check_tail(self, ufp_fail, wq_fail):
        self.profile, self.proc_failure, self.kobj_failure = "absent", "none", "none"
        self.ufp_fail, self.wq_fail = ufp_fail, wq_fail
        self.uc.mem_write(TICKS, struct.pack("<Q", 0x12345678))
        return self.run(True, "zte_touch", "none", NODE)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = (TailProbe(path) for path in (a.stock, a.candidate))
    count = exact = cleanup_differences = 0
    for case in itertools.product((False, True), repeat=2):
        old, new = (model.check_tail(*case) for model in (stock, candidate))
        if old != new:
            # The candidate cleans up on workqueue failure and clears driver data.
            # Stock returns -ENOMEM without those operations.
            stock_dev = bytearray(old[4])
            struct.pack_into("<Q", stock_dev, 0xa8, 0)
            without_cleanup = [event for event in new[1] if event[0] != "zte_touch_deinit"]
            known = (case[1] and old[0] == new[0] == ("return", (-12) & 0xffffffff)
                     and sum(event[0] == "zte_touch_deinit" for event in new[1]) == 1
                     and without_cleanup == old[1] and stock_dev == new[4]
                     and old[2] == new[2] and old[5] == new[5])
            if known:
                cleanup_differences += 1
                count += 1
                continue
            left, right = old[1], new[1]
            first = next(((x, y) for x, y in zip(left, right) if x != y), None)
            raise AssertionError((case, old[0], new[0], first, len(left), len(right),
                [i for i, (x, y) in enumerate(zip(old[4], new[4])) if x != y][:20],
                [i for i, (x, y) in enumerate(zip(old[5], new[5])) if x != y][:20]))
        count += 1
        exact += 1
    print(json.dumps({"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                      "case_count": count, "passed": count, "match": cleanup_differences == 0,
                      "exact_matches": exact, "cleanup_differences": cleanup_differences,
                      "unexpected_differences": 0, "device_access": False,
                      "scope": "Modeled touch reset, UFP and workqueue initialization through completion setup or error return."},
                     indent=2))


if __name__ == "__main__":
    main()
