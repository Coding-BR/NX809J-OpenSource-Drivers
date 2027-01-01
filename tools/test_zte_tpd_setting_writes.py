#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare sysfs setting writes with modeled parsing and callbacks."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from test_zte_tpd_gestures import Touch, DEVICE, STACK, STUB, STOP, arm

USER = 0xb00000
CALLBACK = STUB + 0x800
CALLBACK_TYPE = 0x6af8b499
OFFSETS = {"follow_hand_level": 0xf20, "stability_level": 0xf30,
           "tp_report_rate": 0xf10, "rotation_limit_level": 0xe80,
           "play_game": 0xf08, "fake_sleep": 0xfd0, "screen_off_awake": 0xfe0,
           "one_key": 0xef8}


class Writes(Touch):
    functions = tuple("set_" + name for name in OFFSETS)
    services = dict.fromkeys(("_printk", "kstrtouint_from_user", "__stack_chk_fail"), 0)

    def __init__(self, path):
        with path.open("rb") as f:
            elf = ELFFile(f)
            table = elf.get_section_by_name(".symtab")
            for name in OFFSETS:
                sym, = table.get_symbol_by_name("tpd_set_" + name)
                data = elf.get_section(sym["st_shndx"]).data()
                pos = sym["st_value"]
                assert int.from_bytes(data[pos-4:pos], "little") == CALLBACK_TYPE, name
        super().__init__(path)
        self.uc.mem_map(USER, 0x1000)
        self.uc.mem_write(CALLBACK - 4, struct.pack("<II", CALLBACK_TYPE, 0xd65f03c0))
        self.uc.hook_add(UC_HOOK_CODE, self.callback, begin=CALLBACK, end=CALLBACK)

    def x(self, i):
        return self.uc.reg_read(arm.UC_ARM64_REG_X0 + i)

    def callback(self, uc, pc, size, ctx):
        assert self.x(0) == DEVICE
        self.events.append(self.x(1) & 0xffffffff)
        uc.reg_write(arm.UC_ARM64_REG_X0, (-5 if self.fail_command else 0) & ((1 << 64) - 1))

    def service(self, uc, pc, size, ctx):
        if pc == CALLBACK:
            return
        name = self.stubs[pc]
        if name == "_printk":
            result = 0
        elif name == "kstrtouint_from_user":
            src, count, base, out = (self.x(i) for i in range(4))
            assert src == USER and count == len(self.data) and base == 10
            text = self.data.removesuffix(b"\n")
            valid = bool(text) and all(48 <= byte <= 57 for byte in text)
            value = int(text) if valid else 1 << 32
            result = 0 if value <= 0xffffffff else -22
            if result == 0:
                uc.mem_write(out, struct.pack("<I", value))
        else:
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & ((1 << 64) - 1))

    def run(self, name, data, callback, fail_command):
        uc = self.uc
        self.data, self.events, self.fail_command = data, [], fail_command
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(DEVICE + OFFSETS[name], struct.pack("<Q", CALLBACK if callback else 0))
        uc.mem_write(USER, data or b"\0")
        uc.mem_write(STACK + 0x1000 + 1808, struct.pack("<Q", 0x123456789abcdef0))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK + 0x1000)
        for reg, value in ((arm.UC_ARM64_REG_X0, 0), (arm.UC_ARM64_REG_X1, USER),
                           (arm.UC_ARM64_REG_X2, len(data)), (arm.UC_ARM64_REG_X3, 0),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn["set_" + name][0], STOP, count=4000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return self.x(0), tuple(self.events), bytes(uc.mem_read(DEVICE, 0x2000))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    old, new = (Writes(path) for path in (a.stock, a.candidate))
    cases = 0
    for case in itertools.product(OFFSETS, (b"0\n", b"1", b"4\n", b"255", b"256", b"4294967295",
                                            b"-1", b"x", b""),
                                  (False, True), (False, True)):
        x, y = old.run(*case), new.run(*case)
        if x != y:
            raise AssertionError((case, x[:2], y[:2]))
        name, data, callback, _ = case
        text = data.removesuffix(b"\n")
        valid = bool(text) and all(48 <= byte <= 57 for byte in text) and int(text) <= 0xffffffff
        assert x[0] == (len(data) if valid else (1 << 64) - 22)
        value = int(text) if valid else 0
        if name in ("fake_sleep", "screen_off_awake", "one_key"):
            value = int(value != 0)
        assert x[1] == ((value,) if valid and callback else ())
        cases += 1
    print(json.dumps({"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                      "case_count": cases, "passed": cases, "match": True, "device_access": False,
                      "scope": "Eight setting writers with modeled parsing and typed callbacks."}, indent=2))


if __name__ == "__main__":
    main()
