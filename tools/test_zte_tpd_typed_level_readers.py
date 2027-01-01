#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the typed level and gesture readers with modeled callbacks and reads."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_zte_tpd_level_reads import Readers

NAMES = ('get_follow_hand_level', 'get_stability_level', 'get_tp_report_rate', 'get_rotation_limit_level', 'tp_sensibility_level_read', 'get_fake_sleep', 'get_one_key', 'get_play_game', 'get_screen_off_awake', 'tp_frame_data_read', 'tp_wake_gesture_read')


class LevelReaders(Readers):
    functions = NAMES


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    old, new = (LevelReaders(path) for path in (a.stock, a.candidate))
    count, differences = 0, []
    for case in itertools.product(NAMES, (0, 1, 4), (0, 3), (False, True),
                                  (0, 1, 2, 10), (0, 1, 5)):
        x, y = old.run(*case), new.run(*case)
        count += 1
        if x != y:
            differences.append(dict(case=case, stock=x[:4], candidate=y[:4]))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-len(differences), match=not differences,
                          differences=len(differences), device_access=False,
                          scope="Level readers with modeled callbacks and short reads."), indent=2))
    if differences:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
