#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare remoteproc SSR callbacks with mocked timers and notifier chains."""
import argparse
import json
from pathlib import Path

from test_qcom_q6v5_emulation import Module, MEM, MASK
from unicorn import arm64_const as arm

CALLBACKS = ("ssr_notify_prepare", "ssr_notify_start", "ssr_notify_stop", "ssr_notify_unprepare")


class SSRModule(Module):
    def __init__(self, path):
        super().__init__(path, CALLBACKS)

    def service(self, uc, pc, size, context):
        name = self.names[pc]
        a, b, c = self.x(0), self.x(1), self.x(2)
        if name == "mod_timer":
            self.events.append((name, a - self.subdev, b - self.jiffies))
        elif name == "srcu_notifier_call_chain":
            self.events.append((name, a - self.info, b & 0xffffffff,
                                self.string(self.read(c, 8)).decode(), self.read(c + 8, 1)))
        elif name == "timer_delete_sync":
            self.events.append((name, a - self.subdev))
        else:
            raise AssertionError("Unexpected kernel service " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, 0)

    def exercise(self, callback, crashed, jiffies, label):
        self.events = []
        self.subdev, self.info = MEM + 0x1000, MEM + 0x2000
        self.jiffies = jiffies
        self.put(MEM, bytes(0x10000))
        self.u64(self.subdev + 0x60, self.info)
        self.u64(self.info, MEM + 0x3000)
        self.put(MEM + 0x3000, label.encode() + b"\0")
        self.u64(self.externals["jiffies"], jiffies)
        args = (self.subdev, int(crashed)) if callback == "ssr_notify_stop" else (self.subdev,)
        result = self.invoke(callback, *args)
        return {"result": result & 0xffffffff, "notification": self.read(self.subdev + 0x30, 4),
                "events": self.events}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = SSRModule(args.stock), SSRModule(args.candidate)
    results = []
    for callback in CALLBACKS:
        for crashed in ((False, True) if callback == "ssr_notify_stop" else (False,)):
            for jiffies, label in ((0, "modem"), (123456, "adsp")):
                old = stock.exercise(callback, crashed, jiffies, label)
                new = candidate.exercise(callback, crashed, jiffies, label)
                state = CALLBACKS.index(callback)
                expected = [("mod_timer", 56, 2500),
                            ("srcu_notifier_call_chain", 8, state, label, int(crashed)),
                            ("timer_delete_sync", 56)]
                assert old["notification"] == state and old["events"] == expected
                results.append({"callback": callback, "crashed": crashed, "jiffies": jiffies,
                                "match": old == new, "stock": old, "candidate": new})
    match = all(item["match"] for item in results)
    print(json.dumps({"match": match, "case_count": len(results), "cases": results}, indent=2))
    if not match:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
