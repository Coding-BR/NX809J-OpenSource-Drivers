#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare modeled signal-state transitions at FastRPC wait lock boundaries."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_fastrpc_signal_arm64 import SignalModule, verify_layout


class InterleavedWait(SignalModule):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        if name == "_raw_spin_lock_irqsave":
            self.lock_count += 1
            if self.lock_count == 2 and self.before_relock is not None:
                assert not self.locked
                self.u32(self.sig + 32, self.before_relock)
        super().service(uc, pc, size, ctx)
        if name in ("_raw_spin_lock_irqsave", "_raw_spin_unlock_irqrestore"):
            self.sync.append((name, self.read(self.sig + 32, 4)))
        if name == "_raw_spin_unlock_irqrestore":
            self.unlock_count += 1
            if self.unlock_count == 1 and self.after_unlock is not None:
                assert not self.locked
                self.u32(self.sig + 32, self.after_unlock)

    def interleave(self, signal_id, initial, after_unlock, before_relock, result, wake, timeout):
        self.lock_count = self.unlock_count = 0
        self.sync = []
        self.after_unlock, self.before_relock = after_unlock, before_relock
        outcome = super().scenario(signal_id, initial, True, result, wake, timeout)
        return outcome, self.sync


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "layout"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    layout = verify_layout(a.layout)
    old, new = (InterleavedWait(path, large_sections=True) for path in (a.stock, a.candidate))
    cases = 0
    transitions = (None, 0, 1, 2, 3)
    for case in itertools.product((0, 1023), range(5), transitions, transitions,
                                  (-4, 0, 1), range(5), (0, 100, 0xffffffff)):
        x, y = old.interleave(*case), new.interleave(*case)
        if x != y:
            raise AssertionError((case, x, y))
        cases += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          cases=cases, differences=0, layout=layout, device_access=False,
                          limitations=["State changes occur only at modeled lock boundaries.",
                                       "Real locking, interrupts, tracing and DSP execution remain untested."]),
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
