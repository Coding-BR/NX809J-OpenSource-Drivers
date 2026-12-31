#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare touch-report configuration allocation, commands and cleanup."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_zte_tpd_static_config import StaticConfig, put, TCM, TRANSPORT, DATA, CALLBACK
from test_zte_tpd_buffer_copy import arm, STACK, STOP, ALLOC, DEVICE


class TouchReport(StaticConfig):
    extra_stubs = ("syna_pal_mem_cpy", "syna_pal_mem_free", "__stack_chk_fail")

    def request(self):
        available = self.devices[min(self.device_index, len(self.devices) - 1)]
        self.device_index += 1
        self.calls.append(("syna_request_managed_device", available))
        return DEVICE if available else 0

    def service(self, uc, pc, size, ctx):
        name = self.stubs.get(pc)
        args = [uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(6)]
        if pc == CALLBACK:
            length = args[3] & 0xffffffff
            if length > 64:
                raise ValueError("Unexpected command size")
            self.calls.append(("write_message", args[0], args[1] & 255,
                               bytes(uc.mem_read(args[2], length)), length, args[4], args[5] & 0xffffffff))
            uc.reg_write(arm.UC_ARM64_REG_X0, self.result & 0xffffffffffffffff)
        elif name == "__stack_chk_fail":
            raise ValueError("Stack canary failure")
        elif name == "syna_request_managed_device":
            uc.reg_write(arm.UC_ARM64_REG_X0, self.request())
        elif name == "devm_kmalloc":
            length, flags = args[1] & 0xffffffff, args[2] & 0xffffffff
            self.calls.append((name, args[0], length, flags))
            if length > 64:
                raise ValueError("Unexpected allocation size")
            if not self.fail_alloc:
                uc.mem_write(ALLOC, bytes(length))
            uc.reg_write(arm.UC_ARM64_REG_X0, 0 if self.fail_alloc else ALLOC)
        elif name == "syna_pal_mem_cpy":
            dst, capacity, src, src_capacity, length = args[:5]
            if not dst or length > capacity or length > src_capacity or length > 64:
                raise ValueError("Unexpected copy failure")
            self.calls.append(("memcpy", dst, src, length))
            if length:
                uc.mem_write(dst, bytes(uc.mem_read(src, length)))
            uc.reg_write(arm.UC_ARM64_REG_X0, 0)
        elif name == "syna_pal_mem_free":
            device = self.request()
            if device:
                self.calls.append(("devm_kfree", device, args[0]))
            else:
                self.calls.append(("_printk", "\0013[error] %s: Invalid managed device\n", "syna_pal_mem_free", ()))
            uc.reg_write(arm.UC_ARM64_REG_X0, 0)
        else:
            super().service(uc, pc, size, ctx)

    def run_report(self, present, config, mode, delay, flags, version, capacity, length,
                   devices, fail_alloc, result, valid_cfi=True):
        uc = self.uc
        self.calls, self.devices, self.device_index = [], devices, 0
        self.fail_alloc, self.result, self.trapped = fail_alloc, result, False
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK + 0x1000)
        put(uc, CALLBACK - 4, "<I", 0x24203a8e if valid_cfi else 0)
        uc.mem_write(TCM, bytes(0x2400))
        uc.mem_write(TRANSPORT, bytes(0x40))
        uc.mem_write(DATA, bytes(range(64)))
        uc.mem_write(ALLOC, bytes([0xa5]) * 64)
        put(uc, TCM + 9, "<B", mode)
        put(uc, TCM + 0x48, "<Q", TRANSPORT)
        put(uc, TRANSPORT + 0x14, "<B", flags)
        put(uc, TCM + 0xb0, "<H", version)
        put(uc, TCM + 0xbc, "<H", capacity)
        put(uc, TCM + 0x20c, "<I", 37)
        put(uc, TCM + 0x398, "<Q", CALLBACK)
        for reg, val in ((arm.UC_ARM64_REG_X0, TCM if present else 0),
                         (arm.UC_ARM64_REG_X1, DATA if config else 0),
                         (arm.UC_ARM64_REG_X2, length), (arm.UC_ARM64_REG_X3, delay),
                         (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0xfff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.start, STOP, count=10000)
        if self.trapped:
            return ("cfi_trap", self.calls.copy())
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Touch report did not return")
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                bytes(uc.mem_read(ALLOC, 64)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    old, new = [TouchReport(path, "syna_tcm_set_touch_report_config") for path in (a.stock, a.candidate)]
    cases = itertools.chain([(True, True, 1, 7, 1, 1, 4, 4, (True, True), False, 0, False),
                             (False, False, 0, 0, 0, 0, 0, 0, (False, False), False, 0)],
        ((True, config, mode, delay, flags, version, capacity, length, devices, fail, result, True)
         for config, mode, delay, flags, version, capacity, length, devices, fail, result in
         itertools.product((False, True), (0, 1, 2), (0, 7), (0, 1), (0, 1),
                           (0, 4, 16), (0, 1, 4, 17),
                           ((False, False), (True, False), (True, True)), (False, True), (-5, 0, 7))))
    count, failed, examples = 0, 0, []
    for case in cases:
        x, y = old.run_report(*case), new.run_report(*case)
        count += 1
        if x != y:
            failed += 1
            if len(examples) < 5:
                examples.append({"case": case, "stock": str(x), "candidate": str(y)})
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-failed, match=not failed,
                          examples=examples, device_access=False,
                          scope="Mocked allocation, zero padding, command, cleanup and CFI"), indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
