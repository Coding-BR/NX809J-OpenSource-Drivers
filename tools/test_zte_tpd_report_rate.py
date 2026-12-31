#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare touch report-rate selection with a mocked dynamic command."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_zte_tpd_play_game import PlayGame
from test_zte_tpd_static_config import string_at


class ReportRate(PlayGame):
    def service(self, uc, pc, size, ctx):
        if self.stubs.get(pc) == "_printk":
            from test_zte_tpd_buffer_copy import arm
            x = [uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3)]
            fmt = string_at(uc, x[0])
            self.calls.append(("_printk", fmt, string_at(uc, x[1]),
                               string_at(uc, x[2]) if "%s: %s" in fmt else None))
            uc.reg_write(arm.UC_ARM64_REG_X0, 0)
        else:
            super().service(uc, pc, size, ctx)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    old, new = [ReportRate(path, "syna_dev_set_tp_report_rate") for path in (a.stock, a.candidate)]
    count, failed, examples = 0, 0, []
    for case in itertools.product((False, True), (0, 0x601000),
            (-2147483648, -1, 0, 1, 2, 3, 4, 5, 255, 2147483647),
            (0, 7, 0xffffffff), (-5, 0, 7)):
        x, y = old.run_play(*case), new.run_play(*case)
        count += 1
        if x != y:
            failed += 1
            if len(examples) < 5:
                examples.append({"case": case, "stock": x, "candidate": y})
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-failed, match=not failed,
                          examples=examples, device_access=False,
                          scope="Mocked report-rate commands, input and logging"), indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
