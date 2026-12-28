#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check ST54J detach cleanup and lock ordering with mocked kernel services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_soc_fan_emulation import Module, MEM, MASK, arm
from test_st54jese_ioctl_emulation import COMMANDS, ioc


class DetachModule(Module):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b = self.x(0), self.x(1)
        result = 0
        if name == "mutex_lock":
            assert a not in self.held, ("recursive lock", hex(a))
            if a == self.list_lock:
                assert not self.held, "List lock must precede buffer lock"
            elif a == self.buffer_lock:
                assert not self.held or self.held == {self.list_lock}
            else:
                raise AssertionError(("unknown lock", hex(a)))
            self.held.add(a)
        elif name == "mutex_unlock":
            assert a in self.held
            if a == self.list_lock:
                assert self.buffer_lock not in self.held
            self.held.remove(a)
        elif name in ("_raw_spin_lock_irq", "_raw_spin_unlock_irq", "_dev_info", "_dev_err", "_printk"):
            pass
        elif name == "gpio_free":
            assert self.held == {self.list_lock, self.buffer_lock}
            assert a in self.owned
            self.owned.remove(a)
            self.freed.append(("gpio", a))
        elif name == "__list_del_entry_valid_or_report":
            assert self.list_lock in self.held
            result = 1
        elif name == "device_destroy":
            assert self.list_lock in self.held and self.buffer_lock in self.held
        elif name == "kfree":
            if a:
                assert a not in self.freed_ptrs
                assert a in self.ptrs, hex(a)
                if a == self.data:
                    assert not self.owned and self.list_lock in self.held
                self.freed_ptrs.add(a)
                self.freed.append(("memory", self.ptrs[a]))
        else:
            raise AssertionError(f"Unexpected detach service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def scenario(self, users, pins):
        self.put(MEM, bytes(0x10000))
        self.data, spi, filp, inode = (MEM + x for x in (0x4000, 0x5000, 0x2000, 0x3000))
        self.list_lock = self.symbols["device_list_lock"]
        self.buffer_lock = self.data + 0x28
        self.held, self.freed_ptrs, self.freed = set(), set(), []
        self.owned = set(pins)
        buffers = [MEM + off for off in (0x7000, 0x8000, 0x9000)]
        self.ptrs = {self.data: "data", **{ptr: i for i, ptr in enumerate(buffers)}}
        head, minors = self.symbols["device_list"], self.symbols["minors"]
        entry = self.data + 0x18
        self.u64(head, entry)
        self.u64(head + 8, entry)
        self.u64(entry, head)
        self.u64(entry + 8, head)
        self.u64(minors, 1)
        self.u64(spi + 0x98, self.data)
        self.u64(self.data + 8, spi)
        self.u32(self.data + 0x58, users)
        self.u64(self.data + 0x98, (1 if pins else 0) | (2 if len(pins) == 2 else 0))
        self.u32(self.data + 0x84, pins[0] if pins else 0)
        self.u32(self.data + 0x80, pins[1] if len(pins) == 2 else 0)
        # The mock uses GPIO numbers 17 and 18 for chip and power.
        for off, ptr in zip((0x60, 0x68, 0x70), buffers):
            self.u64(self.data + off, ptr)
        self.u64(filp + 0x20, self.data)
        self.invoke("st54spi_remove", spi)
        assert not self.held and not self.owned
        assert self.read(spi + 0x98, 8) == 0
        assert self.read(self.data + 8, 8) == 0
        assert self.read(self.data + 0x98, 8) == 0
        assert self.read(head, 8) == head and not (self.read(minors, 8) & 1)
        results = []
        if users:
            assert not self.freed_ptrs
            for name, args in (
                    ("st54spi_read", (filp, MEM + 0x1000, 1, 0)),
                    ("st54spi_write", (filp, MEM + 0x1000, 1, 0)),
                    ("st54spi_ioctl", (filp, COMMANDS["rd_mode"], MEM + 0x1000)),
                    ("st54spi_compat_ioctl", (filp, ioc(1, 0, 32), MEM + 0x1000))):
                results.append(self.invoke(name, *args) & 0xffffffff)
                assert not self.held
            assert results == [(-108 & 0xffffffff)] * 4, results
            assert self.invoke("st54spi_release", inode, filp) & 0xffffffff == 0
        assert not self.held and self.freed_ptrs == set(self.ptrs)
        return results


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    module = DetachModule(args.candidate)
    cases = 0
    for users, pins in itertools.product((0, 1), ((), (17,), (17, 18))):
        module.scenario(users, pins)
        cases += 1
    print(json.dumps(dict(candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          cases=cases, unexpected_differences=0,
                          limitations=["Locks and GPIOs are mocked",
                                       "Sequential detach and post-detach calls only",
                                       "No physical hardware or real concurrent scheduling"]), indent=2))


if __name__ == "__main__":
    main()
