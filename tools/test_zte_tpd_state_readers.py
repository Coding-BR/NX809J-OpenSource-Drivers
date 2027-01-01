#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare state proc readers with modeled callbacks, formatting and user copies."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

import test_zte_tpd_level_reads as level
from test_zte_tpd_level_reads import Readers
from test_zte_tpd_gestures import arm

READERS = {
    "tp_smart_cover_read": (4, 0xe38, 4),
    "tp_glove_read": (8, 0xe48, 4),
    "tp_pen_only_read": (1089, 0xf80, 1),
    "tp_fold_state_read": (1148, 0xfb8, 4),
    "suspend_show": (21, 0xe58, 1),
    "headset_state_show": (23, 0xe78, 1),
}
FORMATS = {"suspend_show": ("tp suspend is: %u\n", 30),
           "headset_state_show": ("headset state: %u\n", 30)}


class StateReaders(Readers):
    functions = tuple(READERS)

    def run(self, name, *args):
        self.name = name
        return super().run(name, *args)

    def service(self, uc, pc, size, ctx):
        if self.stubs.get(pc) != "snprintf":
            return super().service(uc, pc, size, ctx)
        dest, limit, fmt, value = (self.x(i) for i in range(4))
        raw = bytearray()
        for i in range(64):
            byte = bytes(uc.mem_read(fmt + i, 1))
            if byte == b"\0":
                break
            raw.extend(byte)
        else:
            raise AssertionError("Unterminated format")
        expected, expected_limit = FORMATS.get(self.name, ("%u\n", 10))
        assert raw.decode() == expected and limit == expected_limit
        text = (expected % (value & 0xffffffff)).encode()
        uc.mem_write(dest, text[:limit - 1] + b"\0")
        self.events.append(("snprintf", text))
        uc.reg_write(arm.UC_ARM64_REG_X0, len(text))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    level.READERS.update(READERS)
    old, new = (StateReaders(path) for path in (a.stock, a.candidate))
    count = 0
    for case in itertools.product(READERS, (0, 1, 4, 255), (0, 3, 127),
                                  (False, True), (0, 1, 2, 10, 40), (0, 1, 5)):
        x, y = old.run(*case), new.run(*case)
        if x != y:
            raise AssertionError((case, x[:4], y[:4]))
        name, initial, updated, callback, size, offset = case
        if offset:
            assert x[:4] == (0, bytes([0xa5]) * 32, offset, ())
        else:
            fmt, _ = FORMATS.get(name, ("%u\n", 10))
            text = (fmt % (updated if callback else initial)).encode()
            n = min(size, len(text))
            assert x[0] == n and x[1][:n] == text[:n] and x[2] == n
            assert ("callback" in x[3]) == callback
        count += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          scope="Cover, glove, pen, fold, suspend and headset reads with modeled callbacks and copies."), indent=2))


if __name__ == "__main__":
    main()
