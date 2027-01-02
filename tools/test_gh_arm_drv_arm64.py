#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare gh_arm_drv ARM64 routines with simulated IRQ and IDR services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from unicorn import UcError
from test_soc_fan_emulation import Module, MEM, MASK, arm


def signed32(value):
    value &= 0xffffffff
    return value - (1 << 32) if value & (1 << 31) else value


class GunArm(Module):
    def reset(self):
        self.events = []
        self.allocated = set()
        self.irqs = {}

    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c, d, e = (self.x(i) for i in range(5))
        result = 0
        if name == "irq_create_fwspec_mapping":
            self.events.append((name, self.read(a, 8), self.read(a + 8, 4),
                                self.read(a + 12, 4), self.read(a + 16, 4), self.read(a + 20, 4)))
            result = 77
        elif name == "idr_alloc":
            start, end = signed32(c), signed32(d)
            self.events.append((name, start, end, e & 0xffffffff, a == b))
            result = (-22 if start < 0 else next((i for i in range(start, end) if i not in self.allocated), -28))
            if result >= 0:
                self.allocated.add(result)
        elif name == "idr_find":
            index = signed32(b)
            self.events.append((name, index))
            result = int(index in self.allocated)
        elif name == "idr_remove":
            index = signed32(b)
            self.events.append((name, index))
            self.allocated.discard(index)
        elif name == "irq_get_irq_data":
            irq = signed32(a)
            self.events.append((name, irq))
            if irq in self.irqs:
                self.u32(MEM + 0x3008, self.irqs[irq])
                result = MEM + 0x3000
        elif name == "irq_dispose_mapping":
            self.events.append((name, signed32(a)))
        elif name == "_printk":
            # Log format strings can have different addresses in the two ELF files.
            self.events.append((name,))
        elif name == "__warn_printk":
            self.events.append((name,))
        else:
            raise AssertionError("Unexpected kernel service " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def snapshot(self):
        return tuple(self.events), tuple(sorted(self.allocated))

    def call(self, name, *args):
        return signed32(self.invoke(name, *args))

    def irq_case(self, virq, trigger, handle):
        self.reset()
        try:
            ret = self.call("gh_get_irq", virq, trigger, handle)
            trap = False
        except UcError:
            ret, trap = None, True
        return ret, trap, self.snapshot()

    def allocation_case(self, base):
        self.reset()
        results = [self.call("gh_get_virq", base, 0) for _ in range(3)]
        first = results[0]
        results += [self.call("gh_put_virq", first), self.call("gh_put_virq", first)]
        return results, self.snapshot()

    def put_irq_case(self, irq, mapped, allocated):
        self.reset()
        if mapped:
            self.irqs[irq] = 42
        if allocated:
            self.allocated.add(10)
        ret = self.call("gh_put_irq", irq)
        return ret, self.snapshot()

    def exit_case(self, kind, length):
        self.reset()
        ptr = MEM + 0x2000
        self.put(ptr, bytes(32))
        self.put(ptr + 2, kind.to_bytes(2, "little"))
        ret = self.call("gh_arch_validate_vm_exited_notif", length, ptr)
        return ret, self.read(ptr + 2, 2), tuple(self.events)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = (GunArm(path, large_sections=True) for path in (args.stock, args.candidate))
    cases = 0

    def compare(method, *values):
        nonlocal cases
        left, right = (getattr(module, method)(*values) for module in (stock, candidate))
        if left != right:
            raise AssertionError((method, values, left, right))
        cases += 1
        return left

    for virq, trigger, handle in itertools.product((0, 31, 32, 33, 1019, 1023, 4096, 5119),
                                                   (1, 4), (0, MEM + 0x1000)):
        result = compare("irq_case", virq, trigger, handle)
        if 32 <= virq <= 1019 or 4096 <= virq <= 5119:
            assert result[0] == 77 and not result[1]
            expected = (3, 0 if virq < 4096 else 2,
                        virq - (32 if virq < 4096 else 4096), trigger)
            assert result[2][0][0] == ("irq_create_fwspec_mapping", handle, *expected)
        else:
            assert result[1] and result[2][0] == (("__warn_printk",),)
    for base in (0, 31, 32, 33, 42, 1018, 1019, 1024, 1051, 1052):
        results, _ = compare("allocation_case", base)
        assert results[-2:] == ([0, -22] if 32 <= base < 1051 else [-22, -22])
    for irq, mapped, allocated in itertools.product((-1, 0, 1, 77), (False, True), (False, True)):
        result, _ = compare("put_irq_case", irq, mapped, allocated)
        assert result == (0 if irq > 0 and mapped and allocated else -22)
    for kind, length in itertools.product(range(6), (0, 8, 12, 16, 64)):
        result, output, _ = compare("exit_case", kind, length)
        valid = kind in (1, 2) or (kind == 3 and length == 12)
        assert result == (0 if valid else -22)
        assert output == (2 if kind == 3 and valid else kind)
    assert stock.call("init_module", 0) == candidate.call("init_module", 0) == 0
    cases += 1
    for module in (stock, candidate):
        module.reset()
        module.invoke("cleanup_module", 0)
        assert not module.events
    cases += 1
    print(json.dumps({"stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                      "cases": cases, "differences": 0,
                      "scope": ["IRQ translation", "virtual IRQ allocation and release",
                                "IRQ disposal", "VM exit reason validation", "module init and exit"],
                      "limits": ["Kernel IRQ and IDR services are simulated.",
                                 "No hypervisor, physical IRQ or suspend/resume tested."]}, indent=2))


if __name__ == "__main__":
    main()
