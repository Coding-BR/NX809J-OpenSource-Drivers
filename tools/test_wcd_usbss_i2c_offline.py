#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare USBSS I2C and register access with synthetic ARM64 services."""
import argparse
from itertools import product
import json
from pathlib import Path

from unicorn import arm64_const as arm
from test_soc_fan_emulation import Module, MEM


class Usbss(Module):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c = (self.x(i) for i in range(3))
        result = 0
        if name == "__kmalloc_noprof":
            if a > 4096:
                raise AssertionError(f"Unexpected allocation {a}")
            result = 0 if self.alloc_fail else MEM + 0x5000
            if result:
                self.put(result, bytes(a))
            self.events.append((name, a, bool(result)))
        elif name == "kfree":
            self.events.append((name, bool(a)))
        elif name == "i2c_transfer":
            messages = []
            for i in range(c):
                p = b + i * 16
                addr, flags, length = (self.read(p + off, 2) for off in (0, 2, 4))
                buf = self.read(p + 8, 8)
                data = bytes(uc.mem_read(buf, length)).hex()
                messages.append((addr, flags, length, data))
            self.events.append((name, messages))
            result = self.responses.pop(0) if self.responses else c
            if result == c and c == 2:
                reg = int(messages[0][3], 16)
                dest = self.read(b + 16 + 8, 8)
                self.byte(dest, reg ^ 0x5a)
        elif name == "blocking_notifier_call_chain":
            self.events.append((name, a - (MEM + 0x1000), b, self.read(c, 1) if c else None))
        elif name == "pm_relax":
            self.events.append((name, a - (MEM + 0x1000)))
        elif name == "i2c_find_device_by_fwnode":
            result = MEM + 0x3000 if self.node_present else 0
        elif name in ("blocking_notifier_chain_register", "blocking_notifier_chain_unregister"):
            self.events.append((name, a - (MEM + 0x1000), b))
            result = self.reg_rc
        elif name not in ("mutex_lock", "mutex_unlock", "_printk", "_dev_err", "_dev_info"):
            raise AssertionError(f"Unexpected service {name}")
        uc.reg_write(arm.UC_ARM64_REG_X0, result & ((1 << 64) - 1))

    def setup(self, responses, alloc_fail, page, valid, client):
        self.events = []
        self.responses = list(responses)
        self.alloc_fail = alloc_fail
        for p in (MEM + 0x1000, MEM + 0x2000, MEM + 0x3000, MEM + 0x4000,
                  MEM + 0x5000, MEM + 0x8000):
            self.put(p, bytes(4096))
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, MEM + 0x8000)
        self.u64(MEM + 0x1000 + 0x10, MEM + 0x3000 if client else 0)
        self.u64(MEM + 0x1000 + 0x98, MEM + 0x2000)
        self.byte(MEM + 0x1000 + 0x138, page)
        self.byte(MEM + 0x1000 + 0x139, valid)
        self.put(MEM + 0x3000 + 2, (0x1a).to_bytes(2, "little"))
        self.u64(MEM + 0x3000 + 0x18, MEM + 0x7000)
        self.put(MEM + 0x4000, b"\x45\x02\xa1\xb2\xc3\xd4")

    def run(self, operation, responses, fail, page, valid, client, reg):
        self.setup(responses, fail, page, valid, client)
        ctx, buf = MEM + 0x1000, MEM + 0x4000
        if operation == "write":
            ret = self.invoke("wcd_usbss_i2c_write_device", ctx, reg, buf + 2, 1)
        elif operation == "page":
            self.put(buf, reg.to_bytes(2, "little"))
            ret = self.invoke("wcd_usbss_page_write", ctx, buf)
        elif operation == "read":
            self.put(buf, reg.to_bytes(2, "little"))
            ret = self.invoke("regmap_bus_read", ctx, buf, 2, buf + 16, 2)
        elif operation == "gather":
            self.put(buf, reg.to_bytes(2, "little"))
            ret = self.invoke("regmap_bus_gather_write", ctx, buf, 2, buf + 2, 1)
        else:
            self.put(buf, reg.to_bytes(2, "little") + b"\xa1")
            ret = self.invoke("regmap_bus_write", ctx, buf, 3)
        return (ret & 0xffffffff, bytes(self.uc.mem_read(ctx + 0x138, 2)).hex(),
                bytes(self.uc.mem_read(buf, 32)).hex(), list(self.events))

    def analog(self, mode, cable, device):
        self.setup((), False, 0, 0, True)
        ctx = MEM + 0x1000
        self.u64(ctx + 8, MEM + 0x7000 if device else 0)
        self.u32(ctx + 0x20, mode)
        self.u32(ctx + 0x170, cable)
        self.invoke("wcd_usbss_usbc_analog_work_fn", ctx + 0x28)
        return list(self.events)

    def notifier(self, operation, node, context, mode, cable, rc):
        self.setup((), False, 0, 0, True)
        ctx = MEM + 0x1000
        self.node_present, self.reg_rc = node, rc
        self.u64(MEM + 0x3000 + 0xb8, ctx if context else 0)
        self.u64(ctx + 8, MEM + 0x7000)
        self.u32(ctx + 0x20, mode)
        self.u32(ctx + 0x170, cable)
        ret = self.invoke("wcd_usbss_" + operation + "_notifier", MEM + 0x6000,
                          MEM + 0x7000 if node else 0)
        return ret & 0xffffffff, list(self.events)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    args = p.parse_args()
    stock, candidate = Usbss(args.stock), Usbss(args.candidate)
    cases = 0
    for case in product(("write", "page", "read", "gather", "single"),
                        ((), (0,), (0, 0), (-5, 1), (-5, -5)),
                        (False, True), (0, 2), (0, 1), (False, True),
                        (0x0045, 0x0245, 0x0346)):
        a, b = stock.run(*case), candidate.run(*case)
        if a != b:
            raise AssertionError(f"I2C mismatch {case}: {a} vs {b}")
        cases += 1
    access_cases = 0
    for name, reg in product(("wcd_usbss_readable_register", "wcd_usbss_writeable_register",
                              "wcd_usbss_volatile_register"), range(1260)):
        a, b = stock.invoke(name, 0, reg), candidate.invoke(name, 0, reg)
        if a != b:
            raise AssertionError(f"Register access mismatch {name} {reg}: {a} vs {b}")
        access_cases += 1
    analog_cases = 0
    for case in product(range(4), range(256), (False, True)):
        a, b = stock.analog(*case), candidate.analog(*case)
        if a != b:
            raise AssertionError(f"Analog mismatch {case}: {a} vs {b}")
        analog_cases += 1
    notifier_cases = 0
    for case in product(("reg", "unreg"), (False, True), (False, True), range(3),
                        (0, 8, 32, 128, 255), (0, -17)):
        a, b = stock.notifier(*case), candidate.notifier(*case)
        if a != b:
            raise AssertionError(f"Notifier mismatch {case}: {a} vs {b}")
        notifier_cases += 1
    print(json.dumps({"i2c_cases": cases, "register_access_cases": access_cases,
                      "analog_work_cases": analog_cases, "notifier_cases": notifier_cases,
                      "match": True, "scope": "mocked I2C, memory allocation and locks"}, indent=2))


if __name__ == "__main__":
    main()
