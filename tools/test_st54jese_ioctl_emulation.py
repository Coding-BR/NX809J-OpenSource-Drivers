#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare scalar ST54J ioctl dispatch with mocked kernel services."""
import argparse
import hashlib
import itertools
import json
import struct
from pathlib import Path

from test_st54jese_spi_emulation import SpiModule
from test_st54jese_power_emulation import PowerModule
from test_soc_fan_emulation import MEM, MASK, arm

# Linux asm-generic ioctl encoding, as used by the target ARM64 kernel.
def ioc(direction, number, size):
    return (direction << 30) | (size << 16) | (ord("k") << 8) | number

COMMANDS = {
    "rd_mode": ioc(2, 1, 1), "wr_mode": ioc(1, 1, 1),
    "rd_lsb": ioc(2, 2, 1), "wr_lsb": ioc(1, 2, 1),
    "rd_bits": ioc(2, 3, 1), "wr_bits": ioc(1, 3, 1),
    "rd_speed": ioc(2, 4, 4), "wr_speed": ioc(1, 4, 4),
    "rd_mode32": ioc(2, 5, 4), "wr_mode32": ioc(1, 5, 4),
    "rd_power": ioc(2, 99, 4), "wr_power": ioc(1, 99, 4),
    "pulse": ioc(0, 98, 0), "unknown": ioc(0, 96, 0),
    "bad_magic": 0x1234,
}


class IoctlModule(SpiModule):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name in ("_dev_info", "_dev_err", "_dev_warn", "_printk",
                    "_raw_spin_lock_irq", "_raw_spin_unlock_irq", "mutex_lock", "mutex_unlock"):
            pass
        elif name == "get_device":
            if a:
                self.refs += 1
            result = a
        elif name == "put_device":
            assert self.refs > 0
            self.refs -= 1
        elif name == "__kmalloc_noprof":
            self.alloc_index += 1
            if self.alloc_index != self.case.get("alloc_fail_at"):
                result = MEM + 0xb000 + (self.alloc_index - 1) * 0x1000
                assert self.alloc_index <= 2
                self.allocs.add(result)
                self.put(result, bytes(0x1000))
        elif name == "kfree":
            assert a in self.allocs, (name, hex(a), self.allocs)
            self.allocs.remove(a)
        elif name in ("__arch_copy_from_user", "__arch_copy_to_user"):
            direction = "from" if name.endswith("from_user") else "to"
            self.copy_index[direction] += 1
            if self.copy_index[direction] == self.case.get("copy_" + direction + "_fail_at"):
                result = c
            elif c:
                self.put(a, bytes(uc.mem_read(b, c)))
        elif name == "spi_setup":
            assert a == MEM + 0x5000
            self.events.append((name, self.read(a + 0x3b0, 4),
                                self.read(a + 0x3ac, 1), self.read(a + 0x398, 4)))
            result = self.case["setup"]
        elif name in ("ktime_get", "usleep_range_state", "gpio_to_desc",
                      "gpiod_set_raw_value", "gpiod_direction_output_raw",
                      "gpiod_direction_input", "gpiod_get_raw_value"):
            return PowerModule.service(self, uc, pc, size, ctx)
        else:
            return super().service(uc, pc, size, ctx)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def scenario(self, case):
        self.case, self.events, self.refs = case, [], 0
        self.now, self.gpios = 100000000, {17: 1, 18: 1}
        self.allocs, self.alloc_index, self.copy_index = set(), 0, {"from": 0, "to": 0}
        self.put(MEM, bytes(0x10000))
        filp, data, spi, user = (MEM + x for x in (0x2000, 0x4000, 0x5000, 0x1000))
        self.u64(filp + 0x20, data)
        self.u64(data + 8, spi if case["connected"] else 0)
        self.u32(data + 0x78, 1000000)
        self.u32(data + 0x7c, 1)
        self.u32(data + 0x80, 17 if case["gpio"] else 0)
        self.u32(data + 0x84, 18 if case["gpio"] else 0)
        self.u64(data + 0x98, 3 if case["gpio"] else 0)
        self.u32(data + 0x90, 1)
        self.u32(data + 0x94, 1)
        self.u32(spi + 0x3b0, case["mode"])
        self.byte(spi + 0x3ac, 8)
        self.u32(spi + 0x398, 2000000)
        self.u32(user, case["value"])
        arg = {"valid": user, "bad": 0xfffffffffffff000}[case["arg"]]
        ret = self.invoke("st54spi_ioctl", filp, COMMANDS[case["command"]], arg) & 0xffffffff
        assert self.refs == 0, (case, self.refs)
        state = tuple(self.read(base + offset, size) for base, offset, size in (
            (user, 0, 4), (spi, 0x3b0, 4), (spi, 0x3ac, 1), (spi, 0x398, 4),
            (data, 0x78, 4), (data, 0x88, 4), (data, 0x8c, 4),
            (data, 0x90, 4), (data, 0x94, 4), (data, 0xb0, 8),
            (data, 0xb8, 8), (data, 0xc0, 8)))
        pointers = tuple(bool(self.read(data + off, 8)) for off in (8, 16))
        return ret, state, pointers, self.events, self.gpios, self.now


    def message_scenario(self, case):
        self.case, self.events, self.refs = case, [], 0
        self.now, self.gpios = 100000000, {17: 1, 18: 1}
        self.allocs, self.alloc_index, self.copy_index = set(), 0, {"from": 0, "to": 0}
        self.put(MEM, bytes(0x10000))
        filp, data, spi, user = (MEM + x for x in (0x2000, 0x4000, 0x5000, 0x1000))
        self.u32(self.symbols["bufsiz"], 32)
        self.u64(filp + 0x20, data)
        self.u64(data + 8, spi if case["connected"] else 0)
        self.u64(data + 0x60, MEM + 0x3000)
        self.u64(data + 0x68, MEM + 0x3800)
        self.u32(data + 0x78, 1000000)
        for i, (length, direction) in enumerate(case["xfers"]):
            tx, rx = MEM + 0x9000 + i * 0x100, MEM + 0xa000 + i * 0x100
            self.put(tx, bytes((j + i) & 255 for j in range(length)))
            self.put(user + i * 32, struct.pack("<QQIIHBBBBBB",
                     tx if direction & 1 else 0, rx if direction & 2 else 0,
                     length, 0, 2, 8, 0, 1, 1, 0, 0))
        cmd = ioc(1, 0, len(case["xfers"]) * 32)
        if case["malformed"]:
            cmd += 1 << 16
        arg = user if case["arg"] == "valid" else 0xfffffffffffff000
        ret = self.invoke("st54spi_ioctl", filp, cmd, arg) & 0xffffffff
        assert not self.allocs and self.refs == 0, (case, self.allocs, self.refs)
        rx = [bytes(self.uc.mem_read(MEM + 0xa000 + i * 0x100, length)).hex()
              for i, (length, _) in enumerate(case["xfers"])]
        return ret, self.events, rx


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    stock, candidate = IoctlModule(args.stock), IoctlModule(args.candidate)
    cases, mismatches = 0, []
    for command, value, setup, connected, arg, mode, gpio in itertools.product(
            COMMANDS, (0, 1, 8, 0xff, 0x1000, 0xffffffff), (0, -22),
            (False, True), ("valid", "bad"), (0, 0xf008), (False, True)):
        case = dict(command=command, value=value, setup=setup, connected=connected,
                    arg=arg, mode=mode, gpio=gpio)
        left, right = stock.scenario(case), candidate.scenario(case)
        cases += 1
        if left != right:
            if len(mismatches) < 8:
                mismatches.append(dict(case=case, stock=left, candidate=right))
    message_cases = 0
    for xfers, status, fault, connected, arg, malformed in itertools.product(
            ([], [(0, 3)], [(16, 3)], [(17, 1), (16, 2)], [(32, 3), (1, 3)]),
            (0, -5), ("none", "alloc1", "alloc2", "from1", "from2", "to1"),
            (False, True), ("valid", "bad"), (False, True)):
        case = dict(xfers=xfers, status=status, connected=connected, arg=arg, malformed=malformed,
                    alloc_fail_at={"alloc1": 1, "alloc2": 2}.get(fault),
                    copy_from_fail_at={"from1": 1, "from2": 2}.get(fault),
                    copy_to_fail_at={"to1": 1}.get(fault),
                    copy_from_fail=False, copy_to_fail=False, alloc_fail=False)
        left, right = stock.message_scenario(case), candidate.message_scenario(case)
        assert left == right, ("message_dispatch", case, left, right)
        message_cases += 1
    for module in (stock, candidate):
        case = dict(xfers=[(16, 3)], status=0, connected=True, arg="valid", malformed=False,
                    copy_from_fail=False, copy_to_fail=False, alloc_fail=False)
        assert module.message_scenario(case)[0] == 16
        assert module.message_scenario(dict(case, status=-5))[0] == (-5 & 0xffffffff)
        assert module.message_scenario(dict(case, connected=False))[0] == (-108 & 0xffffffff)
        assert module.message_scenario(dict(case, alloc_fail_at=2))[0] == (-12 & 0xffffffff)
        assert module.message_scenario(dict(case, copy_from_fail_at=1))[0] == (-14 & 0xffffffff)
        assert module.message_scenario(dict(case, copy_to_fail_at=1))[0] == (-14 & 0xffffffff)
    # Independent checks confirm that the emulated dispatch reaches the expected paths.
    base = dict(value=1, setup=0, connected=True, arg="valid", mode=0xf008, gpio=True)
    for module in (stock, candidate):
        def run(command, **overrides):
            return module.scenario(dict(base, command=command, **overrides))
        assert run("rd_mode")[1][0] & 255 == 8
        assert run("rd_speed")[1][0] == 1000000
        assert run("wr_speed")[1][4] == 1
        assert run("wr_speed", setup=-22)[0] == (-22 & 0xffffffff)
        assert run("wr_speed", setup=-22)[1][4] == 1000000
        assert run("wr_mode32", value=0x1000)[0] == (-22 & 0xffffffff)
        assert run("rd_power")[1][0] == 1
        assert run("pulse")[0] == 0 and any(e[0] == "gpiod_direction_input" for e in run("pulse")[3])
        assert run("rd_mode", connected=False)[0] == (-108 & 0xffffffff)
        assert run("rd_mode", arg="bad")[0] == (-14 & 0xffffffff)
        assert run("bad_magic")[0] == (-25 & 0xffffffff)
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          scalar_cases=cases, message_cases=message_cases, cases=cases + message_cases,
                          differences_sample=mismatches, independent_checks_per_module=17,
                          limitations=["User memory is mapped or rejected by access_ok",
                                       "Kernel services and GPIOs are mocked",
                                       "Concurrent and physical operation are untested"]), indent=2))
    if mismatches:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
