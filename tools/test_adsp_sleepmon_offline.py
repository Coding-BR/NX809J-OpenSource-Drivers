#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare selected ADSP sleep monitor routines using synthetic ARM64 state."""
import argparse
from itertools import product
import json
from pathlib import Path

from test_soc_fan_emulation import Module, MEM
from unicorn import arm64_const as arm


class Sleepmon(Module):
    def __init__(self, path):
        super().__init__(path)
        self.uc.mem_map(MEM + 0x10000, 0x10000)

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        if name == "_printk":
            pass
        elif name in ("__wake_up", "__wake_up_common_lock"):
            self.wakes += 1
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, 0)

    def reset(self):
        self.put(self.symbols["g_adspsleepmon"], bytes(2928))
        self.put(MEM + 0x10000, bytes(0x1000))
        self.wakes = 0

    def flags(self):
        g = self.symbols["g_adspsleepmon"]
        return bytes(self.uc.mem_read(g, 14)).hex()

    def panic(self, config, initial, value, remote, version, rproc):
        self.reset()
        g = self.symbols["g_adspsleepmon"]
        self.byte(g + 6, initial & 1)
        self.byte(g + 7, (initial >> 1) & 1)
        self.byte(g + 8, config & 1)
        self.byte(g + 9, (config >> 1) & 1)
        self.put(g + 10, bytes((initial >> i) & 1 for i in range(4)))
        self.u32(g + 0x50, version)
        self.u64(g + 0x58, MEM + 0x10000 if remote else 0)
        self.u64(g + 0xb10, MEM + 0x10100 if rproc else 0)
        kind = "panic_state" if remote is None else "adsp_panic_state"
        ret = self.invoke("debugfs_" + kind + "_write", 0, value) & 0xffffffff
        after = self.flags()
        self.invoke("debugfs_" + kind + "_read", 0, MEM + 0x10000)
        readback = self.read(MEM + 0x10000, 8)
        if remote is None:
            assert ret == 0 and readback == (config & value & 3)
        elif not remote or version <= 1:
            assert ret == 0xffffffea
        elif not (value & 8) or (rproc and (value & 7)):
            assert ret == 0 and readback == (value & 15)
        else:
            assert ret == 0xffffffea
        return ret, after, readback

    def suspend(self, mode, sessions, lpi):
        self.reset()
        g = self.symbols["g_adspsleepmon"]
        self.u32(g + 0x138, sessions)
        self.u32(g + 0x13c, lpi)
        ret = self.invoke("adspsleepmon_suspend_notify", 0, mode, 0) & 0xffffffff
        state = self.read(g + 3, 1)
        expected = int(mode == 4 and (sessions == 0 or sessions == lpi))
        assert ret == 0 and state == expected and self.wakes == expected
        return ret, state, self.wakes

    def audio(self, entries):
        self.reset()
        base = MEM + 0x10000
        for i, (pid, active) in enumerate(entries):
            self.u32(base + 12 + 8 * i, pid)
            self.u32(base + 16 + 8 * i, active)
        ret = self.invoke("sleepmon_is_audio_active", base) & 0xffffffff
        assert ret == int(any(pid and active and (pid & 0x7f) == 2
                              for pid, active in entries))
        return ret


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    stock, candidate = Sleepmon(args.stock), Sleepmon(args.candidate)
    counts = {}

    def compare(group, method, cases):
        counts[group] = 0
        for case in cases:
            a = getattr(stock, method)(*case)
            b = getattr(candidate, method)(*case)
            if a != b:
                raise AssertionError(f"{group} {case}: stock={a} candidate={b}")
            counts[group] += 1

    compare("local_panic_controls", "panic",
            ((cfg, initial, val, None, 0, False)
             for cfg, initial, val in product(range(4), range(4), range(8))))
    compare("adsp_panic_controls", "panic",
            ((0, initial, val, remote, ver, rproc)
             for initial, val, remote, ver, rproc in
             product((0, 5, 15), range(32), (False, True), (0, 1, 2), (False, True))))
    compare("suspend_notifications", "suspend",
            product(range(8), range(4), range(4)))
    choices = ((0, 0), (2, 0), (2, 1), (130, 1), (3, 1), (0, 1))
    compare("audio_activity", "audio", ((entries,) for entries in product(choices, repeat=5)))
    print(json.dumps({"status": "SELECTED_SIMULATION_MATCH", "cases": counts,
                      "total": sum(counts.values()), "hardware_tested": False}, indent=2))


if __name__ == "__main__":
    main()
