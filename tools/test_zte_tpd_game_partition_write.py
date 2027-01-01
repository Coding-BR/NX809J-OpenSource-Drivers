#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare game partition writes with modeled user copies and formatting."""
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
TAG = 0x64f25fb2


class PartitionWrite(Touch):
    functions = ("tp_game_partition_write",)
    services = dict.fromkeys(("_printk", "memset", "__check_object_size", "_inline_copy_from_user",
                              "snprintf", "__stack_chk_fail", "__fortify_panic", "__arch_copy_from_user",
                              "_copy_from_user", "copy_from_user"), 0)

    def __init__(self, path):
        with path.open("rb") as f:
            elf = ELFFile(f)
            symbols = elf.get_section_by_name(".symtab")
            sym, = symbols.get_symbol_by_name("tpd_set_game_partition")
            pos = sym["st_value"]
            assert int.from_bytes(elf.get_section(sym["st_shndx"]).data()[pos-4:pos], "little") == TAG
            helpers = [s for s in symbols.get_symbol_by_name("_inline_copy_from_user") or []]
        super().__init__(path)
        self.uc.mem_map(USER, 0x2000)
        self.uc.mem_write(CALLBACK - 4, struct.pack("<II", TAG, 0xd65f03c0))
        self.uc.hook_add(UC_HOOK_CODE, self.callback, begin=CALLBACK, end=CALLBACK)
        if helpers and "_inline_copy_from_user" not in self.stubs.values():
            sym = helpers[0]
            addr = 0x100000 + sym["st_value"]
            self.stubs[addr] = "_inline_copy_from_user"
            self.uc.mem_write(addr, struct.pack("<I", 0xd65f03c0))
            self.uc.hook_add(UC_HOOK_CODE, self.service, begin=addr, end=addr)

    def x(self, i):
        return self.uc.reg_read(arm.UC_ARM64_REG_X0 + i)

    def cstring(self, addr, limit):
        return bytes(self.uc.mem_read(addr, limit)).split(b"\0", 1)[0]

    def callback(self, uc, pc, size, context):
        assert self.x(0) == DEVICE
        self.events.append(self.cstring(self.x(1), 1024))
        uc.reg_write(arm.UC_ARM64_REG_X0, 0)

    def service(self, uc, pc, size, context):
        if pc == CALLBACK:
            return
        name = self.stubs[pc]
        a, b, c = (self.x(i) for i in range(3))
        if name == "_printk" or name == "__check_object_size":
            result = 0
        elif name == "memset":
            uc.mem_write(a, bytes([b & 255]) * c)
            result = a
        elif name in ("_inline_copy_from_user", "__arch_copy_from_user", "_copy_from_user", "copy_from_user"):
            uc.mem_write(a, bytes(uc.mem_read(b, c)))
            result = 0
        elif name == "snprintf":
            data = self.cstring(self.x(3), 1024) + b"\n"
            if b:
                uc.mem_write(a, data[:b-1] + b"\0")
            result = len(data)
        elif name in ("__stack_chk_fail", "__fortify_panic"):
            raise AssertionError(name)
        else:
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result)

    def run(self, data):
        uc = self.uc
        self.events = []
        uc.mem_write(DEVICE, bytes(0x2000))
        uc.mem_write(DEVICE + 0xf50, struct.pack("<Q", CALLBACK))
        uc.mem_write(USER, data or b"\0")
        uc.mem_write(STACK + 0x1000 + 1808, struct.pack("<Q", 0x123456789abcdef0))
        uc.reg_write(arm.UC_ARM64_REG_SP_EL0, STACK + 0x1000)
        for reg, val in ((arm.UC_ARM64_REG_X0, 0), (arm.UC_ARM64_REG_X1, USER),
                         (arm.UC_ARM64_REG_X2, len(data)), (arm.UC_ARM64_REG_X3, 0),
                         (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            uc.reg_write(reg, val)
        uc.emu_start(self.fn[self.functions[0]][0], STOP, count=30000)
        assert uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        return self.x(0), tuple(self.events), bytes(uc.mem_read(DEVICE + 65, 1024))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    old, new = (PartitionWrite(path) for path in (a.stock, a.candidate))
    cases = [b"", b"0", b"1\n", b"game", b"game\0rest"]
    cases += [b"x" * n for n in (2, 31, 64, 255, 1023, 1024, 1025)]
    for data in cases:
        x, y = old.run(data), new.run(data)
        if x != y:
            raise AssertionError((len(data), x[:2], y[:2]))
        assert x[0] == (len(data) if len(data) <= 1024 else (1 << 64) - 22)
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=len(cases), passed=len(cases), match=True, device_access=False,
                          scope="Partition writer, modeled user copies, callback and formatting."), indent=2))


if __name__ == "__main__":
    main()
