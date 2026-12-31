#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare touch level bit packing and command failures on ARM64."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_zte_tpd_report_rate import ReportRate
from test_zte_tpd_static_config import put, TCM


class TouchLevel(ReportRate):
    def run_level(self, present, device, value, delay, result, fields):
        for offset, field in zip((0x5fc, 0x600, 0x604), fields):
            put(self.uc, TCM + offset, "<I", field)
        return self.run_play(present, device, value, delay, result)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    count, failed, examples = 0, 0, []
    for kind in ("follow_hand", "sensibility", "stability"):
        symbol = "syna_dev_set_" + kind + "_level"
        old, new = [TouchLevel(path, symbol) for path in (a.stock, a.candidate)]
        for case in itertools.product((False, True), (0, TCM + 0x1000),
                (-2147483648, -1, 0, 1, 2, 3, 4, 5, 2147483647), (0, 37), (-5, 0, 7),
                ((0, 0, 0), (1, 2, 3), (15, 15, 15),
                 (0xffffffff, 0x10000, 0x12345678))):
            x, y = old.run_level(*case), new.run_level(*case)
            count += 1
            if x != y:
                failed += 1
                if len(examples) < 5:
                    examples.append({"symbol": symbol, "case": case, "stock": x, "candidate": y})
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-failed, match=not failed,
                          examples=examples, device_access=False,
                          scope="Mocked touch levels, packed fields, command failures and logs"), indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
