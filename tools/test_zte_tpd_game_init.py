#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare game-mode dispatch and touch identification with modeled devices."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_zte_tpd_gestures import Touch, DEVICE, STACK, STOP, arm

TCM, INFO, SETTINGS = 0xe00000, 0xf00000, 0x1000000
MASK = (1 << 64) - 1


class GameInit(Touch):
    functions = ("tpd_set_play_game", "tpd_init_tpinfo")
    services = dict.fromkeys(("_printk", "syna_dev_set_play_game", "strcpy", "memcpy"), 0)

    def __init__(self, path):
        super().__init__(path)
        for addr in (TCM, INFO, SETTINGS):
            self.uc.mem_map(addr, 0x2000)

    def x(self, i):
        return self.uc.reg_read(arm.UC_ARM64_REG_X0 + i)

    def string(self, addr):
        data = bytearray()
        for i in range(256):
            c = self.uc.mem_read(addr+i, 1)[0]
            if not c:
                return bytes(data)
            data.append(c)
        raise AssertionError("Unterminated string")

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z = (self.x(i) for i in range(3))
        result = 0
        if name == "syna_dev_set_play_game":
            self.events.append((name, x, y & 0xffffffff, z & 0xffffffff))
            result = self.result
        elif name == "strcpy":
            uc.mem_write(x, self.string(y)+b"\0")
            result = x
        elif name == "memcpy":
            if z:
                uc.mem_write(x, bytes(uc.mem_read(y, z)))
            result = x
        elif name != "_printk":
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)

    def put(self, address, fmt, value):
        self.uc.mem_write(address, struct.pack(fmt, value))

    def run(self, name, present, ready, current, request, flag, delay, result):
        uc = self.uc
        self.events, self.result = [], result
        for addr in (DEVICE, TCM, INFO, SETTINGS):
            uc.mem_write(addr, bytes(0x2000))
        self.put(DEVICE+0xdb8, "<Q", TCM if present else 0)
        self.put(DEVICE+16, "<I", 3)
        self.put(TCM, "<Q", INFO)
        self.put(TCM+624, "<Q", SETTINGS)
        self.put(TCM+1404, "<I", ready)
        self.put(TCM+1500, "<I", current)
        self.put(INFO+12, "<I", 0x12345678)
        self.put(INFO+198, ">H", 0x2345)
        self.put(INFO+524, "<I", delay)
        self.put(SETTINGS+184, "<I", int(bool(flag)))
        self.put(SETTINGS+188, "<B", flag)
        self.put(STACK+0x1000+1808, "<Q", 0x123456789abcdef0)
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK+0x1000)
        for reg, val in ((arm.UC_ARM64_REG_X0, DEVICE), (arm.UC_ARM64_REG_X1, request),
                         (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK+0x3ff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.fn[name][0], STOP, count=30000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (self.x(0) & 0xffffffff, tuple(self.events),
                bytes(uc.mem_read(DEVICE, 0x2000)), bytes(uc.mem_read(TCM, 0x2000)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    p.add_argument("--report-only", action="store_true")
    a = p.parse_args()
    old, new = (GameInit(path) for path in (a.stock, a.candidate))
    counts, differences = {}, []
    callback_cases = 0
    for name in GameInit.functions:
        if name == "tpd_init_tpinfo":
            cases = [(True, 1, 0, 0, 0, 0, 0)]
        else:
            cases = itertools.product((False, True), (0, 1), (0, 1), (0, 1, 2),
                                      (0, 1, 2), (0, 1, 0x1234), (0, -5))
        counts[name] = 0
        for case in cases:
            x, y = old.run(name, *case), new.run(name, *case)
            counts[name] += 1
            if name == "tpd_set_play_game":
                present, ready, current, request, flag, delay, result = case
                called = present and ready and current != request
                expected = (("syna_dev_set_play_game", TCM, request,
                             0 if flag & 1 else delay),) if called else ()
                assert x[0] == (3 if present else 0xffffffea) and x[1] == expected
                callback_cases += bool(called)
            else:
                assert x[0] == 0 and x[2][0xd18:0xd28] == b"synaptics_3910V\0"
                assert struct.unpack_from("<II", x[2], 0xd00) == (0x12345678, 0x2345)
            if x != y:
                differences.append(dict(function=name, case=case, stock_return=x[0],
                                        candidate_return=y[0], stock_events=x[1],
                                        candidate_events=y[1],
                                        device_offsets=[i for i,(v,w) in enumerate(zip(x[2],y[2])) if v != w][:12],
                                        tcm_offsets=[i for i,(v,w) in enumerate(zip(x[3],y[3])) if v != w][:12]))
    total = sum(counts.values())
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=total, passed=total-len(differences), match=not differences,
                          differences=len(differences), examples=differences[:5], cases=counts,
                          callback_cases=callback_cases,
                          device_access=False,
                          scope="Game dispatch and identification with modeled device data and command."), indent=2))
    if differences and not a.report_only:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
