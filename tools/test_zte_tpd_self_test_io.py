#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare self-test read/write allocation, callbacks and cleanup offline."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_cover_reads import CoverReaders
from test_zte_tpd_level_reads import CALLBACK, OUTPUT, CALLBACK_TYPE
from test_zte_tpd_gestures import DEVICE, STACK, STOP, arm

BUF, CTX, VALUE, PAYLOAD, CACHE = (0xc00000 + n for n in (0, 0x2000, 0x2100, 0x3000, 0x10000))
TYPE_SHOW = 0x64f25fb2


class SelfTestIO(CoverReaders):
    functions = ("tp_self_test_read", "tp_self_test_write")
    services = dict.fromkeys(("__kmalloc_cache_noprof", "simple_read_from_buffer", "kfree",
                              "vfree", "tp_alloc_tp_firmware_data", "_printk", "__stack_chk_fail"), 0)
    external_data = {"kmalloc_caches": CACHE}
    extra_sections = ((".codetag.alloc_tags", 0xe00000),)

    def __init__(self, path):
        # Include the candidate cleanup helpers in the emulated text section.
        self.functions = (*type(self).functions, "tp_free_tp_firmware_data",
                          "tpd_reset_fw_data_pos_and_size")
        super().__init__(path)
        del self.functions
        self.uc.mem_map(BUF, 0x5000)
        self.uc.mem_map(CACHE, 0x2000)
        self.uc.mem_write(CACHE + 0x60, struct.pack("<Q", CACHE + 0x1000))

    def callback(self, uc, pc, size, context):
        assert self.x(0) == DEVICE
        self.events.append(("callback", self.name))
        if self.name == "tp_self_test_read":
            assert self.x(1) == BUF
            uc.mem_write(BUF, b"self-test data!!")
            result = self.result
        else:
            uc.mem_write(DEVICE + 0x448, struct.pack("<I", self.result))
            result = 0
        uc.reg_write(arm.UC_ARM64_REG_X0, result)

    def service(self, uc, pc, size, context):
        if pc == CALLBACK:
            return
        name = self.stubs[pc]
        x, y, z, w = (self.x(i) for i in range(4))
        result = 0
        if name == "__kmalloc_cache_noprof":
            assert y == 3520 and z == 4096
            self.events.append(("alloc",))
            if self.race:
                uc.mem_write(OUTPUT + 0x100, struct.pack("<Q", 1))
            result = 0 if self.fail else BUF
        elif name == "tp_alloc_tp_firmware_data":
            assert x == 0x100000
            self.events.append(("alloc_firmware",))
            if self.fail:
                result = -12
            else:
                uc.mem_write(DEVICE + 0xc58, struct.pack("<Q", CTX))
                uc.mem_write(CTX, struct.pack("<QQ", VALUE, PAYLOAD))
        elif name == "simple_read_from_buffer":
            length = self.x(4)
            pos = int.from_bytes(uc.mem_read(z, 8), "little")
            assert x == OUTPUT and w == BUF and length <= 4096
            result = min(y, max(0, length-pos))
            if result:
                uc.mem_write(x, bytes(uc.mem_read(w+pos, result)))
            uc.mem_write(z, struct.pack("<Q", pos+result))
            self.events.append(("read", y, length, result))
        elif name in ("kfree", "vfree"):
            assert x in (0, BUF, CTX, PAYLOAD)
            self.events.append((name, x))
        elif name == "__stack_chk_fail":
            raise AssertionError("Stack check failed")
        elif name != "_printk":
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & ((1 << 64) - 1))

    def run(self, name, present, valid, fail, race, state, result, count, offset):
        uc = self.uc
        self.name, self.fail, self.race, self.result = name, fail, race, result
        self.events, self.trap = [], None
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(BUF, bytes(0x5000))
        uc.mem_write(DEVICE + 0x448, struct.pack("<I", 77))
        if state:
            uc.mem_write(DEVICE + 0xc58, struct.pack("<Q", CTX))
            uc.mem_write(CTX, struct.pack("<QQ", VALUE, PAYLOAD if state == 2 else 0))
        slot = 0xf98 if name == "tp_self_test_read" else 0xfa0
        uc.mem_write(DEVICE + slot, struct.pack("<Q", CALLBACK if present else 0))
        tag = TYPE_SHOW if name == "tp_self_test_read" else CALLBACK_TYPE
        uc.mem_write(CALLBACK - 4, struct.pack("<II", tag ^ (not valid), 0xd65f03c0))
        uc.mem_write(OUTPUT, bytes([0xa5]) * 0x1000)
        uc.mem_write(OUTPUT + 0x100, struct.pack("<Q", offset))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK + 0x1000)
        for reg, val in ((arm.UC_ARM64_REG_X0, 0), (arm.UC_ARM64_REG_X1, OUTPUT),
                         (arm.UC_ARM64_REG_X2, count), (arm.UC_ARM64_REG_X3, OUTPUT + 0x100),
                         (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.fn[name][0], STOP, count=8000)
        assert self.trap or uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (None if self.trap else self.x(0), tuple(self.events), self.trap,
                bytes(uc.mem_read(OUTPUT, 64)), bytes(uc.mem_read(OUTPUT + 0x100, 8)),
                bytes(uc.mem_read(DEVICE, 0x2000)), bytes(uc.mem_read(CTX, 0x108)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--report-only", action="store_true")
    a = p.parse_args()
    stock, candidate = (SelfTestIO(path) for path in (a.stock, a.candidate))
    cases = calls = traps = race_cleanups = 0
    differences = []
    for case in itertools.product(SelfTestIO.functions, (False, True), (False, True),
                                  (False, True), (False, True), (0, 1, 2), (0, 3, 16),
                                  (0, 8, 32), (0, 1)):
        x, y = stock.run(*case), candidate.run(*case)
        name, present, valid, fail, race, state, result, count, offset = case
        events = x[1]
        if name == "tp_self_test_read":
            if offset:
                assert x[0] == 0 and not events and not x[2]
            elif fail:
                assert x[0] == (1 << 64) - 12 and events == (("alloc",),)
            elif race:
                assert x[0] == 0 and events == (("alloc",),)
            elif present and not valid:
                assert x[2] == (0x8228, True, TYPE_SHOW) and events == (("alloc",),)
            else:
                length = result if present else 0
                expected = [("alloc",)]
                if present:
                    expected.append(("callback", name))
                expected.extend((("read", count, length, min(count, length)), ("kfree", BUF)))
                if state == 2:
                    expected.append(("vfree", PAYLOAD))
                if state:
                    expected.append(("kfree", CTX))
                assert x[0] == length and events == tuple(expected) and not x[2]
        elif fail:
            assert x[0] == (1 << 64) - 12 and events == (("alloc_firmware",),)
        elif present and not valid:
            assert x[2] == (0x8228, True, CALLBACK_TYPE)
        else:
            expected = (("alloc_firmware",),) + ((("callback", name),) if present else ())
            assert x[0] == count and events == expected and not x[2]
        if (name == "tp_self_test_read" and race and not fail and not offset
                and y[1] == x[1] + (("kfree", BUF),)
                and x[:1] + x[2:] == y[:1] + y[2:]):
            race_cleanups += 1
        elif x != y:
            differences.append(dict(case=case, stock_return=x[0], candidate_return=y[0],
                                    stock_events=x[1], candidate_events=y[1],
                                    stock_trap=x[2], candidate_trap=y[2]))
        cases += 1
        calls += any(e[0] == "callback" for e in x[1])
        traps += bool(x[2])
    assert calls and traps
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=cases, passed=cases-len(differences), match=not differences,
                          intentional_race_cleanups=race_cleanups, exact_matches=cases-race_cleanups-len(differences),
                          differences=len(differences), examples=differences[:6], callback_cases=calls,
                          cfi_trap_cases=traps, device_access=False,
                          scope="Self-test I/O with modeled allocation, callbacks and cleanup. The candidate frees the allocation on an offset race."), indent=2))
    if differences and not a.report_only:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
