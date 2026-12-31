#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare TouchComm resource release with mocked managed-device availability."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_static_config import StaticConfig, TCM, put
from test_zte_tpd_buffer_copy import MEM, STACK, STOP, arm

OFFSETS = (0x2d0, 0x288, 0x240, 0x190, 0x148, 0x100)
MANAGED = MEM + 0x6000


class Release(StaticConfig):
    extra_stubs = ("syna_request_managed_device",)

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(3))
        result = 0
        if name == "_printk":
            def string(address):
                data = bytearray()
                for i in range(128):
                    b = uc.mem_read(address+i, 1)[0]
                    if not b:
                        return data.decode("ascii")
                    data.append(b)
                raise ValueError("Unterminated log string")
            function = string(y)
            self.calls.append((name, function, z & 0xff if function == "syna_tcm_buf_release" else None))
        elif name == "syna_request_managed_device":
            available = bool(self.mask & (1 << self.index))
            self.index += 1
            self.calls.append((name, available))
            result = MANAGED if available else 0
        elif name == "devm_kfree":
            self.calls.append((name, x, y))
        else:
            raise ValueError("Unexpected service " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result)

    def run_release(self, present, data_mask, device_mask, depths):
        uc = self.uc
        self.calls, self.index, self.mask, self.trapped = [], 0, device_mask, False
        uc.mem_write(TCM, bytes([0xa5])*0x400)
        put(uc, TCM, "<Q", TCM + 0x500)
        put(uc, TCM+0x48, "<Q", TCM + 0x600)
        for i, (offset, depth) in enumerate(zip(OFFSETS, depths)):
            pointer = MEM + 0x1000 + i*0x100 if data_mask & (1 << i) else 0
            put(uc, TCM+offset, "<QII", pointer, 0x1234+i, 0x4321+i)
            put(uc, TCM+offset+0x40, "<B", depth)
        for reg, value in ((arm.UC_ARM64_REG_X0, TCM if present else 0),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK+0xfff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.start, STOP, count=15000)
        if self.trapped or uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Release did not return")
        return self.calls.copy(), bytes(uc.mem_read(TCM, 0x400))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = [Release(path, "syna_tcm_remove_device") for path in (a.stock, a.candidate)]
    masks = [0, 63, *(1 << i for i in range(6)), *(63 ^ (1 << i) for i in range(6))]
    depths = ((0,)*6, (1, 2, 3, 4, 5, 255), (0, 1, 0, 255, 0, 2))
    cases = itertools.chain(((True, m, d, t) for m, d, t in itertools.product(masks, range(128), depths)),
                            [(False, 0, 0, depths[0])])
    count, failed, examples = 0, 0, []
    for case in cases:
        old, new = stock.run_release(*case), candidate.run_release(*case)
        count += 1
        if old != new:
            failed += 1
            if len(examples) < 3:
                examples.append(dict(case=case, stock_calls=old[0], candidate_calls=new[0],
                                     same_memory=old[1] == new[1]))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-failed, match=not failed, examples=examples,
                          device_access=False,
                          scope="Release ordering, managed-device failures, buffer bookkeeping and log categories; services mocked."), indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
