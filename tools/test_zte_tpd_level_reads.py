#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare touch level readers with modeled formatting and user copies."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from unicorn import UC_HOOK_CODE
from elftools.elf.elffile import ELFFile
from test_zte_tpd_gestures import Touch, DEVICE, STACK, STUB, STOP, arm

OUTPUT = 0xb00000
CALLBACK = STUB + 0x800
# Device field offset, callback offset, field width.
READERS = {
    "get_follow_hand_level": (1128, 0xf28, 4),
    "get_stability_level": (1132, 0xf38, 4),
    "get_tp_report_rate": (1124, 0xf18, 4),
    "get_rotation_limit_level": (12, 0xe88, 4),
    "tp_sensibility_level_read": (64, 0xf60, 1),
    "get_fake_sleep": (1152, 0xfc8, 4),
    "get_one_key": (1112, 0xef0, 4),
    "get_play_game": (1116, 0xf00, 4),
    "get_screen_off_awake": (1156, 0xfd8, 4),
    "tp_frame_data_read": (1120, 0x1000, 4),
    "tp_palm_mode_read": (1144, 0xfa8, 4),
    "tp_single_aod_read": (1104, 0xec8, 4),
    "tp_single_game_read": (1108, 0xed8, 4),
    "tp_single_tap_read": (1100, 0xeb8, 4),
    "tp_wake_gesture_read": (0, 0xe28, 4),
}

CALLBACK_NAMES = ("tpd_get_follow_hand_level", "tpd_get_stability_level",
                  "tpd_get_tp_report_rate", "tpd_get_rotation_limit_level",
                  "tpd_get_sensibility_level", "tpd_get_fake_sleep", "tpd_get_one_key",
                  "tpd_get_play_game", "tpd_get_screen_off_awake", "tpd_get_frame_data",
                  "tpd_get_palm_mode", "tpd_get_singleaodgesture", "tpd_get_singlegamegesture",
                  "tpd_get_singlefpgesture", "tpd_get_wakegesture")
CALLBACK_TYPE = 0x73fc0d79


class Readers(Touch):
    functions = tuple(READERS)
    services = dict.fromkeys(("_printk", "snprintf", "simple_read_from_buffer", "__stack_chk_fail"), 0)

    def __init__(self, path):
        with path.open("rb") as f:
            elf = ELFFile(f)
            table = elf.get_section_by_name(".symtab")
            for name in CALLBACK_NAMES:
                sym, = table.get_symbol_by_name(name)
                data = elf.get_section(sym["st_shndx"]).data()
                pos = sym["st_value"]
                assert int.from_bytes(data[pos - 4:pos], "little") == CALLBACK_TYPE, name
        super().__init__(path)
        self.uc.mem_map(OUTPUT, 0x1000)
        self.uc.mem_write(CALLBACK - 4, struct.pack("<II", CALLBACK_TYPE, 0xd65f03c0))
        self.uc.hook_add(UC_HOOK_CODE, self.callback, begin=CALLBACK, end=CALLBACK)

    def callback(self, uc, pc, size, ctx):
        assert self.x(0) == DEVICE
        self.events.append("callback")
        uc.mem_write(DEVICE + self.field, self.new_value.to_bytes(self.width, "little"))
        uc.reg_write(arm.UC_ARM64_REG_X0, 0)

    def x(self, i):
        return self.uc.reg_read(arm.UC_ARM64_REG_X0 + i)

    def service(self, uc, pc, size, ctx):
        if pc == CALLBACK:
            return
        name = self.stubs[pc]
        if name == "_printk":
            result = 0
        elif name == "snprintf":
            dest, limit, fmt, value = (self.x(i) for i in range(4))
            assert bytes(uc.mem_read(fmt, 4)) == b"%u\n\0" and limit == 10
            text = f"{value & 0xffffffff}\n".encode()
            uc.mem_write(dest, text[:limit - 1] + b"\0")
            result = len(text)
            self.events.append((name, text))
        elif name == "simple_read_from_buffer":
            dest, count, offset, source, length = (self.x(i) for i in range(5))
            pos = int.from_bytes(uc.mem_read(offset, 8), "little")
            assert dest == OUTPUT and pos == 0
            n = min(count, length)
            if n:
                uc.mem_write(dest, bytes(uc.mem_read(source, n)))
            uc.mem_write(offset, struct.pack("<Q", pos + n))
            self.events.append((name, count, length))
            result = n
        else:
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result)

    def run(self, name, initial, updated, callback, count, offset):
        uc = self.uc
        self.field, cb_offset, self.width = READERS[name]
        self.new_value, self.events = updated, []
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(DEVICE + self.field, initial.to_bytes(self.width, "little"))
        uc.mem_write(DEVICE + cb_offset, struct.pack("<Q", CALLBACK if callback else 0))
        uc.mem_write(OUTPUT, bytes([0xa5]) * 0x1000)
        uc.mem_write(OUTPUT + 0x100, struct.pack("<Q", offset))
        uc.mem_write(STACK + 0x1000 + 1808, struct.pack("<Q", 0x123456789abcdef0))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK + 0x1000)
        for reg, val in ((arm.UC_ARM64_REG_X0, 0), (arm.UC_ARM64_REG_X1, OUTPUT),
                         (arm.UC_ARM64_REG_X2, count), (arm.UC_ARM64_REG_X3, OUTPUT + 0x100),
                         (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.fn[name][0], STOP, count=4000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return (self.x(0), bytes(uc.mem_read(OUTPUT, 32)), int.from_bytes(uc.mem_read(OUTPUT + 0x100, 8), "little"),
                tuple(self.events), bytes(uc.mem_read(DEVICE, 0x2000)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    old, new = (Readers(path) for path in (a.stock, a.candidate))
    cases = 0
    for case in itertools.product(READERS, (0, 1, 4), (0, 3), (False, True),
                                  (0, 1, 2, 10), (0, 1, 5)):
        x, y = old.run(*case), new.run(*case)
        if x != y:
            raise AssertionError((case, x[:4], y[:4]))
        name, initial, updated, callback, count, offset = case
        if offset:
            assert x[:4] == (0, bytes([0xa5]) * 32, offset, ())
        else:
            text = f"{updated if callback else initial}\n".encode()
            size = min(count, len(text))
            assert x[0] == size and x[1][:size] == text[:size] and x[2] == size
            assert ("callback" in x[3]) == callback
        cases += 1
    print(json.dumps({"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                      "case_count": cases, "passed": cases, "match": True, "device_access": False,
                      "scope": "Level and gesture readers, callback, short reads and offsets; formatting and user copies modeled."}, indent=2))


if __name__ == "__main__":
    main()
