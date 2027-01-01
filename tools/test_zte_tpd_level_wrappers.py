#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare touch setting wrappers with mocked controller commands."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from test_zte_tpd_gestures import Touch, TEXT, DEVICE, STACK, STUB, STOP, arm

TCM, HW, STATE = (0xb00000 + n * 0x2000 for n in range(3))
CALLBACK = STUB + 0x800
PAIRS = {
    "tpd_set_follow_hand_level": ("syna_dev_set_follow_hand_level", 384, 4),
    "tpd_set_stability_level": ("syna_dev_set_stability_level", 385, 4),
    "tpd_set_tp_report_rate": ("syna_dev_set_tp_report_rate", 382, 4),
    "tpd_set_sensibility_level": ("syna_dev_set_sensibility_level", 383, 4),
    "tpd_set_rotation_limit_level": ("syna_dev_set_display_rotation", 387, 3),
}


class Levels(Touch):
    functions = tuple(PAIRS)

    def __init__(self, path):
        super().__init__(path)
        self.uc.mem_map(TCM, 0x6000)
        with path.open("rb") as f:
            elf = ELFFile(f)
            symbols = elf.get_section_by_name(".symtab")
            targets = {}
            for callback, _, _ in PAIRS.values():
                sym, = symbols.get_symbol_by_name(callback)
                targets[TEXT + sym["st_value"]] = callback
        self.uc.mem_write(CALLBACK, struct.pack("<I", 0xd65f03c0))
        self.uc.hook_add(UC_HOOK_CODE, self.callback, begin=CALLBACK, end=CALLBACK)
        for start, length in self.fn.values():
            found = 0
            for pc in range(start, start + length, 4):
                word, = struct.unpack("<I", self.uc.mem_read(pc, 4))
                if word & 0xfc000000 != 0x94000000:
                    continue
                delta = word & 0x03ffffff
                if delta & 0x02000000:
                    delta -= 0x04000000
                if pc + delta * 4 in targets:
                    self.uc.mem_write(pc, struct.pack("<I", 0x94000000 | (((CALLBACK-pc) >> 2) & 0x03ffffff)))
                    found += 1
            assert found == 1

    def service(self, uc, pc, size, ctx):
        if pc != CALLBACK:
            super().service(uc, pc, size, ctx)

    def callback(self, uc, pc, size, ctx):
        self.events.append(tuple(uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3)))
        uc.reg_write(arm.UC_ARM64_REG_X0, self.command_result & 0xffffffff)

    def run(self, name, present, mode, hw_state, delay, value, command_result):
        uc = self.uc
        self.events, self.command_result = [], command_result
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(TCM, bytes(0x6000))
        def put(addr, fmt, *v):
            uc.mem_write(addr, struct.pack(fmt, *v))
        put(DEVICE + 0xdb8, "<Q", TCM if present else 0)
        put(DEVICE + 16, "<I", 2)
        put(TCM, "<Q", STATE)
        put(TCM + 78 * 8, "<Q", HW)
        put(TCM + 351 * 4, "<I", mode & 0xffffffff)
        put(STATE + 524, "<I", delay)
        put(HW + 184, "<IB", hw_state & 1, (hw_state >> 1) & 1)
        for reg, val in ((arm.UC_ARM64_REG_X0, DEVICE), (arm.UC_ARM64_REG_X1, value & 0xffffffff),
                         (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.fn[name][0], STOP, count=4000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, tuple(self.events),
                bytes(uc.mem_read(TCM, 0x1000)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    old, new = (Levels(path) for path in (a.stock, a.candidate))
    count = 0
    for case in itertools.product(PAIRS, (False, True), (0, 1, 2), range(4),
                                  (0, 37), (-1, 0, 1, 3, 4, 255), (-5, 0, 7)):
        name, present, mode, hw_state, delay, value, result = case
        x, y = old.run(*case), new.run(*case)
        if x != y:
            raise AssertionError((case, x[:2], y[:2]))
        _, field, limit = PAIRS[name]
        if not present:
            assert x[0] == (-22 & 0xffffffff) and not x[1]
        else:
            v = (value & 255) if name == "tpd_set_sensibility_level" else value
            v = 4 if name == "tpd_set_sensibility_level" and v & 0xfc else min(v, limit)
            assert x[0] == 0 and int.from_bytes(x[2][field*4:field*4+4], "little") == v & 0xffffffff
            expected_arg = 2 if name == "tpd_set_rotation_limit_level" else v & 0xffffffff
            assert x[1] == (((TCM, expected_arg, 0 if hw_state == 3 else delay),) if mode == 1 else ())
        count += 1
    print(json.dumps({"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                      "case_count": count, "passed": count, "match": True, "device_access": False,
                      "scope": "Five setting wrappers, controller command arguments and state; commands and logs modeled."}, indent=2))


if __name__ == "__main__":
    main()
