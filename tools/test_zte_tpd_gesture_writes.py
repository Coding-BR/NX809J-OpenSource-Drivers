#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare gesture sysfs writes with modeled parsing and typed callbacks."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from test_zte_tpd_gestures import Touch, DEVICE, STACK, STUB, STOP, arm
from test_zte_tpd_setting_writes import Writes, CALLBACK, CALLBACK_TYPE, USER

# Sysfs function, callback field offset, controller function.
WRITERS = {
    "tp_single_game_write": (0xee0, "tpd_set_singlegamegesture"),
    "tp_single_aod_write": (0xed0, "tpd_set_singleaodgesture"),
    "tp_single_tap_write": (0xec0, "tpd_set_singlefpgesture"),
    "tp_palm_mode_write": (0xfb0, "tpd_set_palm_mode"),
    "tp_wake_gesture_write": (0xe30, "tpd_enable_wakegesture"),
    "tp_frame_data_write": (0xff8, "tpd_set_frame_data"),
}
GESTURES = frozenset(tuple(WRITERS)[:3])


class GestureWrites(Writes):
    functions = tuple(WRITERS)

    def __init__(self, path):
        with path.open("rb") as f:
            elf = ELFFile(f)
            table = elf.get_section_by_name(".symtab")
            for _, name in WRITERS.values():
                sym, = table.get_symbol_by_name(name)
                data = elf.get_section(sym["st_shndx"]).data()
                pos = sym["st_value"]
                assert int.from_bytes(data[pos-4:pos], "little") == CALLBACK_TYPE, name
        Touch.__init__(self, path)
        self.uc.mem_map(USER, 0x1000)
        self.uc.mem_write(CALLBACK - 4, struct.pack("<II", CALLBACK_TYPE, 0xd65f03c0))
        self.uc.hook_add(UC_HOOK_CODE, self.callback, begin=CALLBACK, end=CALLBACK)

    def run(self, name, data, callback, fail_command):
        uc = self.uc
        self.data, self.events, self.fail_command = data, [], fail_command
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(DEVICE + WRITERS[name][0], struct.pack("<Q", CALLBACK if callback else 0))
        uc.mem_write(USER, data or b"\0")
        uc.mem_write(STACK + 0x1000 + 1808, struct.pack("<Q", 0x123456789abcdef0))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK + 0x1000)
        for reg, value in ((arm.UC_ARM64_REG_X0, 0), (arm.UC_ARM64_REG_X1, USER),
                           (arm.UC_ARM64_REG_X2, len(data)), (arm.UC_ARM64_REG_X3, 0),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.fn[name][0], STOP, count=4000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return self.x(0), tuple(self.events)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    old, new = (GestureWrites(path) for path in (a.stock, a.candidate))
    cases = 0
    for case in itertools.product(WRITERS, (b"0\n", b"1", b"4\n", b"255", b"256",
                                          b"4294967295", b"-1", b"x", b""),
                                  (False, True), (False, True)):
        x, y = old.run(*case), new.run(*case)
        if x != y:
            raise AssertionError((case, x, y))
        name, data, callback, _ = case
        text = data.removesuffix(b"\n")
        valid = bool(text) and all(48 <= byte <= 57 for byte in text) and int(text) <= 0xffffffff
        value = int(text) if valid else 0
        if name in GESTURES:
            value = 5 if value else 0
        else:
            value = int(value != 0)
        assert x == ((len(data) if valid else (1 << 64) - 22), ((value,) if valid and callback else ()))
        cases += 1
    print(json.dumps({"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                      "case_count": cases, "passed": cases, "match": True, "device_access": False,
                      "scope": "Six gesture sysfs writers, modeled parsing and controller callbacks."}, indent=2))


if __name__ == "__main__":
    main()
