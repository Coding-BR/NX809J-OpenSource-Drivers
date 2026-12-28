#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare ICNSS2 state queries and event names with synthetic ARM64 memory."""
import argparse
from itertools import product
import json
from pathlib import Path

from test_soc_fan_emulation import Module, MEM


class Icnss(Module):
    def __init__(self, path, state_offset, config_offset):
        super().__init__(path, large_sections=True)
        self.state_offset = state_offset
        self.config_offset = config_offset

    def service(self, uc, pc, size, ctx):
        raise AssertionError("Unexpected external call: " + self.names[pc])

    def state(self, present, bits, config):
        priv = MEM + 0x1000
        self.put(priv, bytes(0x2000))
        self.u64(self.symbols["penv"], priv if present else 0)
        # Offsets observed separately in the stock and candidate instructions.
        self.u64(priv + self.state_offset, bits)
        self.u64(priv + self.config_offset, config)
        results = []
        for name in ("icnss_is_fw_ready", "icnss_is_fw_down", "icnss_is_rejuvenate",
                     "icnss_is_pdr", "icnss_is_low_power", "icnss_get_device_config"):
            results.append(self.invoke(name))
        expected = [
            int(present and bool(bits & (1 << 2))),
            int(present and bool(bits & ((1 << 9) | (1 << 13) | (1 << 15)))),
            int(present and bool(bits & (1 << 15))),
            int(present and bool(bits & (1 << 18))),
            int(present and bool(bits & (1 << 26))),
            config if present else 0,
        ]
        assert results == expected, (results, expected)
        return results

    def event(self, function, value):
        return self.string(self.invoke(function, value)).decode()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    stock = Icnss(args.stock, 0x728, 0x1748)
    candidate = Icnss(args.candidate, 0x728, 0x1748)
    counts = {"state_sets": 0, "event_names": 0}
    positions = (2, 9, 13, 15, 18, 26)
    for present, values, config in product((False, True), range(1 << len(positions)),
                                            (0, 0x123456789abcdef0, 0xffffffffffffffff)):
        bits = sum(((values >> i) & 1) << bit for i, bit in enumerate(positions))
        a, b = stock.state(present, bits, config), candidate.state(present, bits, config)
        assert a == b, (present, bits, config, a, b)
        counts["state_sets"] += 1
    for name, value in product(("icnss_soc_wake_event_to_str", "icnss_driver_event_to_str"),
                               (*range(24), 0xffffffff)):
        a, b = stock.event(name, value), candidate.event(name, value)
        assert a == b, (name, value, a, b)
        counts["event_names"] += 1
    print(json.dumps({"status": "SELECTED_SIMULATION_MATCH", "cases": counts,
                      "hardware_tested": False}, indent=2))


if __name__ == "__main__":
    main()
