#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare TouchComm allocation and cleanup using mocked kernel services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_zte_tpd_static_config import StaticConfig, TCM, put
from test_zte_tpd_buffer_copy import MEM, STACK, STOP, arm

PLATFORM, OUT, OWNER, DATA, MANAGED = (MEM+n for n in (0x4000, 0x4100, 0x4200, 0x5000, 0x6000))


class Allocate(StaticConfig):
    data_symbols = {"unused": 0}  # Map .bss lock-class keys.
    extra_stubs = ("syna_request_managed_device", "__mutex_init", "__init_swait_queue_head")

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(3))
        result = 0
        if name == "_printk":
            pass  # Diagnostic text is outside the functional comparison.
        elif name == "syna_request_managed_device":
            available = bool(self.mask & (1 << self.index))
            self.index += 1
            self.calls.append((name, available))
            result = MANAGED if available else 0
        elif name == "devm_kmalloc":
            self.calls.append((name, x, y, z))
            if x != MANAGED or y not in (0x23e8, 4):
                raise ValueError("Unexpected allocation")
            if self.fail != y:
                result = TCM if y == 0x23e8 else DATA
                uc.mem_write(result, bytes(y))
        elif name == "devm_kfree":
            self.calls.append((name, x, y))
        elif name in ("__mutex_init", "__init_swait_queue_head"):
            label = bytearray()
            for i in range(64):
                value = uc.mem_read(y+i, 1)[0]
                if not value:
                    break
                label.append(value)
            else:
                raise ValueError("Unterminated lock name")
            if name == "__mutex_init":
                if self.mutex_key is None:
                    self.mutex_key = z
                if self.mutex_key != z:
                    raise ValueError("Inconsistent mutex lock class")
            self.calls.append((name, x, label.decode("ascii")))
        elif name in ("mutex_lock", "mutex_unlock"):
            self.calls.append((name, x))
        elif name == "memset":
            if z > 0x10000:
                raise ValueError("Unexpected memset")
            uc.mem_write(x, bytes([y & 0xff])*z)
            result = x
        else:
            raise ValueError("Unexpected service " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result)

    def run_allocate(self, interface, owner, chunks, fail, mask):
        uc = self.uc
        self.calls, self.index, self.mask, self.fail, self.trapped = [], 0, mask, fail, False
        self.mutex_key = None
        uc.mem_write(TCM, bytes([0xa5])*0x23e8)
        uc.mem_write(DATA, bytes([0xa5])*16)
        uc.mem_write(PLATFORM, bytes(0x40))
        put(uc, PLATFORM+0xc, "<II", *chunks)
        put(uc, PLATFORM+0x20, "<QQ", 0x1111 if interface & 2 else 0,
            0x2222 if interface & 4 else 0)
        put(uc, OUT, "<Q", 0xabcdef)
        for reg, val in ((arm.UC_ARM64_REG_X0, OUT),
                         (arm.UC_ARM64_REG_X1, PLATFORM if interface & 1 else 0),
                         (arm.UC_ARM64_REG_X2, OWNER if owner else 0),
                         (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK+0xfff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.start, STOP, count=20000)
        if self.trapped or uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Allocation did not return")
        result = uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff
        return (result, self.calls.copy(), bytes(uc.mem_read(OUT, 8)),
                bytes(uc.mem_read(TCM, 0x23e8)), bytes(uc.mem_read(DATA, 16)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = [Allocate(path, "syna_tcm_allocate_device") for path in (a.stock, a.candidate)]
    masks = [0, 0x3ff, 0x155, 0x2aa, *(0x3ff ^ (1 << i) for i in range(10))]
    cases = itertools.product(range(8), (False, True), ((0, 0), (16, 32), (0xffffffff, 1)),
                              (0, 4, 0x23e8), masks)
    count, failed, examples = 0, 0, []
    for case in cases:
        old, new = stock.run_allocate(*case), candidate.run_allocate(*case)
        count += 1
        if old != new:
            failed += 1
            if len(examples) < 3:
                examples.append(dict(case=case, stock_result=old[0], candidate_result=new[0],
                                     stock_calls=old[1], candidate_calls=new[1],
                                     same_output=old[2] == new[2], same_state=old[3] == new[3],
                                     same_data=old[4] == new[4]))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-failed, match=not failed, examples=examples,
                          device_access=False,
                          scope="Selected initialization state, service order, allocation failures and cleanup. Logging and mutex internals are mocked."), indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
