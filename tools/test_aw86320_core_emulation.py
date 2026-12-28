#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare selected AW86320 routines using an emulated I2C bus. No device access."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_soc_fan_emulation import Module, MEM, MASK, arm

CTX, CLIENT, ADAPTER = MEM + 0x2000, MEM + 0x4000, MEM + 0x5000
DATA, ALLOCATION = MEM + 0x6000, MEM + 0x7000


def signed32(value):
    value &= 0xffffffff
    return value - 0x100000000 if value & 0x80000000 else value


class AWModule(Module):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name == "_printk":
            pass
        elif name == "__const_udelay":
            self.events.append(("udelay", a))
        elif name == "usleep_range_state":
            self.events.append(("usleep", a, b, c))
        elif name == "cancel_delayed_work_sync":
            assert a == CTX + 0x2c8
            self.events.append(("cancel",))
        elif name == "init_timer_key":
            assert a == CTX + 0x2e8 and b == self.externals["delayed_work_timer_fn"]
            assert c == 0x200000 and d == 0 and self.x(4) == 0
            self.events.append(("timer", c))
        elif name == "__msecs_to_jiffies":
            self.events.append(("jiffies", a & 0xffffffff))
            result = ((a & 0xffffffff) + 3) // 4
        elif name == "queue_delayed_work_on":
            assert a == 32 and b == MEM + 0x9000 and c == CTX + 0x2c8
            self.events.append(("queue", a, d))
            result = 1
        elif name == "__kmalloc_noprof":
            if self.alloc_failures:
                self.alloc_failures -= 1
            else:
                result = ALLOCATION
        elif name == "kfree":
            assert a == ALLOCATION
        elif name == "memcpy":
            self.put(a, bytes(uc.mem_read(b, c)) if c else b"")
            result = a
        elif name == "i2c_transfer_buffer_flags":
            assert a == CLIENT and d == 0 and 0 < c <= 64
            payload = bytes(uc.mem_read(b, c))
            result = self.next_result(c)
            self.events.append(("write", payload.hex(), result))
            if result == c and len(payload) == 3:
                self.regs[payload[0]] = int.from_bytes(payload[1:], "big")
        elif name == "i2c_transfer":
            assert a == ADAPTER and c == 2
            assert self.read(b, 2) == 0x58 and self.read(b + 4, 2) == 1
            assert self.read(b + 16, 2) == 0x58
            assert self.read(b + 18, 2) & 1 and self.read(b + 20, 2) == 2
            reg = self.read(self.read(b + 8, 8), 1)
            result = self.next_result(2)
            self.events.append(("read", reg, result))
            if result == 2:
                self.put(self.read(b + 24, 8), self.regs.get(reg, 0).to_bytes(2, "big"))
        else:
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def next_result(self, success):
        return self.failures.pop(0) if self.failures else success

    def run_case(self, case):
        name, args, failures, alloc_failures, initial = case
        self.events, self.failures = [], list(failures)
        self.alloc_failures = alloc_failures
        self.regs = {5: initial, 4: initial ^ 0xffff, 0x14: initial}
        for addr, size in ((CTX, 0x400), (CLIENT, 0x100), (DATA, 0x100), (ALLOCATION, 0x100)):
            self.put(addr, bytes(size))
        self.u64(CTX + 0x1e8, CLIENT)
        self.u64(self.symbols["g_aw86320"], CTX)
        if "system_wq" in self.externals:
            self.u64(self.externals["system_wq"], MEM + 0x9000)
        self.u32(CTX + 0x10, 0x12345678)
        self.put(CLIENT + 2, b"\x58\0")
        self.u64(CLIENT + 0x18, ADAPTER)
        self.put(DATA, bytes(range(32)))
        if name == "haptic_i2c_read":
            ret = signed32(self.invoke(name, CTX, args[0], DATA + 0x40))
            value = self.read(DATA + 0x40, 2)
        elif name == "haptic_i2c_writes":
            ret = signed32(self.invoke(name, CTX, args[0], DATA, args[1]))
            value = None
        elif name == "haptic_i2c_write":
            ret = signed32(self.invoke(name, CTX, *args))
            value = None
        elif name == "haptic_i2c_write_bits":
            self.invoke(name, CTX, *args)
            ret, value = None, None
        elif name == "irq_handle":
            ret = signed32(self.invoke(name, 7, CTX))
            value = None
        elif name == "aw86320_play_mode":
            mode, mode2, mode1 = args
            self.byte(CTX + 1, 7)
            self.byte(CTX + 0x345, mode2)
            self.byte(CTX + 0x346, mode1)
            self.invoke(name, CTX, mode)
            ret, value = None, self.read(CTX + 1, 1)
        elif name == "aw86320_timecheck_work_handle":
            self.invoke(name)
            ret, value = None, self.read(CTX + 0x10, 4)
        elif name == "aw86320_timecheck_work_init":
            self.u32(CTX + 0x0c, args[0])
            self.invoke(name, CTX)
            ret = None
            if self.read(CTX + 0x2c8, 8):
                value = (self.read(CTX + 0x2c8, 8),
                         self.read(CTX + 0x2d0, 8) == CTX + 0x2d0,
                         self.read(CTX + 0x2d8, 8) == CTX + 0x2d0,
                         self.read(CTX + 0x2e0, 8) == self.symbols[name.replace("_init", "_handle")])
            else:
                value = None
        elif name == "aw86320_play_atsin0":
            duration, frequency, level, mode2, mode1, wave_a, wave_b = args
            self.u32(CTX + 0x0c, duration)
            self.byte(CTX + 0x345, mode2)
            self.byte(CTX + 0x346, mode1)
            self.u32(CTX + 0x348, wave_a)
            self.u32(CTX + 0x34c, wave_b)
            self.invoke(name, duration, frequency, level)
            ret = None
            value = (self.read(CTX + 1, 1), self.read(CTX + 0x10, 4),
                     self.read(CTX + 0x2c8, 8))
        else:
            self.invoke(name, CTX)
            ret, value = None, None
        return (ret, value, self.events, sorted(self.regs.items()))


def cases():
    failures = [(), (-5,), (-5, -5, -5, -5, -5), (0,), (1,), (-5, 0, 1)]
    for failure, initial in itertools.product(failures, (0, 0x1234, 0xffff)):
        for reg in (0, 4, 5, 0xff):
            yield ("haptic_i2c_read", (reg,), failure, 0, initial)
            for value in (0, 0x1234, 0xffff, 0x12345678):
                yield ("haptic_i2c_write", (reg, value), failure, 0, initial)
            for mask, value in ((0, 0xffff), (0xffff, 0), (0xfdff, 0), (0xff00, 0x1234)):
                yield ("haptic_i2c_write_bits", (reg, mask, value), failure, 0, initial)
            for length in (0, 1, 2, 8, 16):
                yield ("haptic_i2c_writes", (reg, length), failure, 0, initial)
        for name in ("aw86320_misc_para_init", "aw86320_interrupt_setup", "irq_handle"):
            yield (name, (), failure, 0, initial)
    for count in (1, 2, 5, 6):
        for name, args in (("haptic_i2c_writes", (5, 2)),
                           ("haptic_i2c_write", (5, 0x1234)),
                           ("aw86320_misc_para_init", ())):
            yield (name, args, (), count, 0x1234)
    for failure, mode, mode2, mode1 in itertools.product(
            failures, (0, 1, 255), (0, 1, 2), (0, 1, 2)):
        yield ("aw86320_play_mode", (mode, mode2, mode1), failure, 0, 0)
    for failure, initial in itertools.product(failures, (0, 0x100, 0xf00)):
        yield ("aw86320_play_stop", (), failure, 0, initial)
        yield ("aw86320_timecheck_work_handle", (), failure, 0, initial)
    for duration in (0, 1, 1023, 1024, 1025, 2000, 0x7fffffff, 0x80000000, 0xffffffff):
        yield ("aw86320_timecheck_work_init", (duration,), (), 0, 0)
    for duration, frequency, level, mode2, mode1 in itertools.product(
            (0, 1, 1022, 1023, 1024, 0x10001), (0, 90, 91, 0x10001),
            (0, 500, 501), (0, 1), (0, 1)):
        yield ("aw86320_play_atsin0", (duration, frequency, level, mode2, mode1, 1, 1),
               (), 0, 0)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = AWModule(args.stock), AWModule(args.candidate)
    count = 0
    for case in cases():
        expected, actual = stock.run_case(case), candidate.run_case(case)
        if expected != actual:
            raise AssertionError(f"Case {case!r}\\nstock {expected!r}\\ncandidate {actual!r}")
        count += 1
    print(json.dumps({
        "schema": 1, "status": "PASS", "cases": count,
        "stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
        "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
        "scope": "Selected I2C, register setup, IRQ, playback and time-check paths with mocked services",
        "limits": ["No hardware or module loading", "Logging and allocation internals omitted",
                   "No probe, firmware, complete playback or lifecycle validation"],
    }, indent=2))


if __name__ == "__main__":
    main()
