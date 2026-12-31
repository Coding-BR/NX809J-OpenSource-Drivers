#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare MTP update command construction without accessing hardware."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from test_zte_tpd_flash_caller import FlashCaller, TCM, OLD, NEW, DEVICE
from test_zte_tpd_buffer_copy import STACK, STOP, arm
from test_zte_tpd_static_config import put


class UpdateCaller(FlashCaller):
    extra_stubs = ("syna_tcm_set_up_flash_access", "syna_tcm_switch_fw_mode",
                   "syna_tcm_write_flash", "__mutex_init", "__stack_chk_fail", "__fortify_panic")

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z, w, v, u = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(6))
        result = 0
        if name in ("_printk", "__mutex_init"):
            pass
        elif name in ("__stack_chk_fail", "__fortify_panic"):
            raise ValueError("Stack check failed")
        elif name == "syna_tcm_set_up_flash_access":
            assert x == TCM and y
            flag = int.from_bytes(uc.mem_read(TCM+0x388, 4), "little")
            self.calls.append(("setup", z & 0xffffffff, w & 0xffffffff, flag))
            result = self.case["setup"]
            if result >= 0:
                put(uc, y+0x20, "<Q", TCM+0xe0 if self.case["boot"] else 0)
                put(uc, y+0x2c, "<I", self.case["block"])
                put(uc, y+0x3c, "<I", self.case["page"])
                put(uc, TCM+0xe0, "<B", self.case["version"])
                put(uc, TCM+9, "<B", self.case["after"])
        elif name == "syna_request_managed_device":
            available = self.case["managed"][min(self.index, len(self.case["managed"])-1)]
            self.index += 1
            self.calls.append(("managed", available))
            result = DEVICE if available else 0
        elif name == "devm_kmalloc":
            assert x == DEVICE and 0 < y <= 256
            self.calls.append(("alloc", y, z & 0xffffffff))
            result = 0 if self.case["fail"] else NEW
            if result and z & 0x100:  # __GFP_ZERO in the target kernel
                uc.mem_write(NEW, bytes(256))
        elif name == "devm_kfree":
            assert x == DEVICE
            if y == NEW:
                self.freed += 1  # Candidate releases its temporary allocation.
            else:
                self.calls.append(("free", y))
        elif name in ("memcpy", "memset"):
            assert z <= 256
            if z:
                uc.mem_write(x, bytes(uc.mem_read(y, z)) if name == "memcpy"
                             else bytes([y & 255])*z)
            result = x
        elif name == "syna_tcm_write_flash":
            assert x == TCM and y and w == NEW and 0 < v <= 256
            flag = int.from_bytes(uc.mem_read(TCM+0x388, 4), "little")
            self.calls.append(("write", z & 0xffffffff, v & 0xffffffff,
                               u & 0xffffffff, bytes(uc.mem_read(w, v)), flag))
            result = self.case["write"]
        elif name == "syna_tcm_switch_fw_mode":
            assert x == TCM
            self.calls.append(("switch", y & 255, z & 0xffffffff))
        else:
            raise ValueError("Unexpected service " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run_case(self, case, dirty=False):
        uc = self.uc
        self.case, self.calls, self.index, self.freed = case, [], 0, 0
        uc.mem_write(TCM, bytes(0x400))
        put(uc, TCM+9, "<B", case["mode"])
        put(uc, TCM+0x20c, "<I", 100)
        put(uc, TCM+0x1e8, "<I", 17)
        uc.mem_write(OLD, bytes(range(256)))
        uc.mem_write(NEW, bytes([0xcc if dirty else 0])*256)
        args = (TCM if case["device"] else 0, OLD if case["data"] else 0,
                case["length"], case["offset"], case["delay"])
        for i, v in enumerate(args):
            uc.reg_write(arm.UC_ARM64_REG_X0+i, v)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK+0xfff0)
        uc.emu_start(self.start, STOP, count=20000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        flag = int.from_bytes(uc.mem_read(TCM+0x388, 4), "little")
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(), flag)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = (UpdateCaller(path, "syna_tcm_update_mtp_data")
                        for path in (a.stock, a.candidate))
    count = 0
    for length, offset, block, version, mode, delay, write in itertools.product(
            (1, 4, 5, 16), (0, 1, 7), (1, 4, 8), (2, 3), (1, 11),
            (0, 1), (-5, 0)):
        case = dict(length=length, offset=offset, block=block, version=version,
                    mode=mode, after=11, delay=delay, write=write, setup=0,
                    boot=True, managed=(True,), fail=False, device=True, data=True, page=256)
        old, new = stock.run_case(case), candidate.run_case(case)
        assert old == new, (case, old, new)
        assert candidate.freed == sum(c[0] == "alloc" for c in new[1])
        count += 1
    base = dict(length=4, offset=0, block=4, version=3, mode=11, after=11,
                delay=1, write=0, setup=0, boot=True, managed=(True,), fail=False,
                device=True, data=True, page=256)
    for change in (dict(setup=-5), dict(managed=(False,)), dict(fail=True),
                   dict(device=False), dict(data=False), dict(length=0)):
        case = dict(base, **change)
        assert stock.run_case(case) == candidate.run_case(case), case
        count += 1
    # These guards reject invalid inputs. The dirty allocator verifies zero padding.
    for change in (dict(boot=False), dict(block=0), dict(offset=0xffffffff)):
        result, calls, flag = candidate.run_case(dict(base, **change))
        assert result == 0xffffffea and not flag and not any(c[0] == "write" for c in calls)
    result, calls, flag = candidate.run_case(dict(base, length=5), dirty=True)
    payload = next(c[4] for c in calls if c[0] == "write")
    assert result == 8 and payload == bytes(range(5))+bytes(3) and not flag
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count, match=True, device_access=False,
                          intentional_safety_cases=4,
                          scope="Mocked MTP writes only. The stock allocation uses __GFP_ZERO. The candidate also frees its temporary allocation."),
                     indent=2))


if __name__ == "__main__":
    main()
