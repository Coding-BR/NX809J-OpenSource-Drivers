#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare cover, glove and fold readers with modeled callbacks and copies."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from unicorn import UC_HOOK_INTR
from test_zte_tpd_level_reads import Readers, CALLBACK, OUTPUT, CALLBACK_TYPE
from test_zte_tpd_gestures import DEVICE, STACK, STOP, arm

READERS = {"tp_smart_cover_read": (4, 0xe38), "tp_glove_read": (8, 0xe48),
           "tp_fold_state_read": (1148, 0xfb8)}


class CoverReaders(Readers):
    functions = tuple(READERS)

    def __init__(self, path):
        super().__init__(path)
        self.uc.hook_add(UC_HOOK_INTR, self.interrupt)

    def interrupt(self, uc, number, context):
        pc = uc.reg_read(arm.UC_ARM64_REG_PC)
        instruction, = struct.unpack("<I", uc.mem_read(pc, 4))
        assert number == 7 and instruction & 0xffe0001f == 0xd4200000
        immediate = (instruction >> 5) & 0xffff
        assert immediate in (0x8228, 0x8229)
        self.trap = (immediate, self.x(immediate & 31) == CALLBACK, self.x(17) & 0xffffffff)
        uc.emu_stop()

    def run(self, name, initial, updated, presence, count, offset):
        uc = self.uc
        self.field, cb_offset = READERS[name]
        self.width, self.new_value, self.events, self.trap = 4, updated, [], None
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(DEVICE + self.field, struct.pack("<I", initial))
        uc.mem_write(DEVICE + cb_offset, struct.pack("<Q", CALLBACK if presence else 0))
        uc.mem_write(CALLBACK - 4, struct.pack("<II", CALLBACK_TYPE ^ (presence == 2), 0xd65f03c0))
        uc.mem_write(OUTPUT, bytes([0xa5]) * 0x1000)
        uc.mem_write(OUTPUT + 0x100, struct.pack("<Q", offset))
        uc.mem_write(STACK + 0x1000 + 1808, struct.pack("<Q", 0x123456789abcdef0))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK + 0x1000)
        for reg, val in ((arm.UC_ARM64_REG_X0, 0), (arm.UC_ARM64_REG_X1, OUTPUT),
                         (arm.UC_ARM64_REG_X2, count), (arm.UC_ARM64_REG_X3, OUTPUT + 0x100),
                         (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.fn[name][0], STOP, count=4000)
        assert self.trap or uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (None if self.trap else self.x(0), bytes(uc.mem_read(OUTPUT, 32)),
                int.from_bytes(uc.mem_read(OUTPUT + 0x100, 8), "little"), tuple(self.events),
                self.trap, bytes(uc.mem_read(DEVICE, 0x2000)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--report-only", action="store_true")
    a = p.parse_args()
    old, new = (CoverReaders(path) for path in (a.stock, a.candidate))
    cases = traps = calls = 0
    differences = []
    for case in itertools.product(READERS, (0, 1, 4), (0, 3), (0, 1, 2),
                                  (0, 1, 2, 10), (0, 1, 5)):
        x, y = old.run(*case), new.run(*case)
        name, initial, updated, presence, count, offset = case
        if not offset and presence == 2:
            assert x[4] == (0x8228, True, CALLBACK_TYPE) and not x[3], case
        elif offset:
            assert x[:5] == (0, bytes([0xa5]) * 32, offset, (), None), case
        else:
            text = f"{updated if presence else initial}\n".encode()
            n = min(count, len(text))
            assert x[0] == n and x[1][:n] == text[:n] and x[2] == n, case
            assert ("callback" in x[3]) == bool(presence), case
        if x != y:
            differences.append(dict(case=case, stock_trap=x[4], candidate_trap=y[4],
                                    stock_return=x[0], candidate_return=y[0]))
        cases += 1
        traps += bool(x[4])
        calls += "callback" in x[3]
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=cases, passed=cases-len(differences), match=not differences,
                          differences=len(differences), examples=differences[:6],
                          callback_cases=calls, cfi_trap_cases=traps, device_access=False,
                          scope="Three readers, modeled callback, formatting, short reads and offsets."), indent=2))
    if differences and not a.report_only:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
