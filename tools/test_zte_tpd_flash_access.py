#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare flash-access setup with mocked identification and boot information."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from test_zte_tpd_buffer_copy import BufferCopy, CODE, MEM, STACK, STUB, STOP, arm
from test_zte_tpd_static_config import put
from test_zte_tpd_dev_probe import TASK

TCM, ACCESS = MEM+0x8000, MEM+0x9000


class FlashAccess(BufferCopy):
    extra_stubs = ("syna_tcm_identify", "syna_tcm_switch_fw_mode",
                   "syna_tcm_get_boot_info", "__stack_chk_fail")

    def __init__(self, path):
        super().__init__(path, 0, "syna_tcm_set_up_flash_access")
        self.uc.mem_map(TASK, 0x80000)
        self.uc.reg_write(arm.UC_ARM64_REG_SP_EL0, TASK)
        put(self.uc, TASK+0x710, "<Q", 0x12345678)
        with path.open("rb") as f:
            symbols = ELFFile(f).get_section_by_name(".symtab")
            selected = (symbols.get_symbol_by_name("syna_tcm_set_up_flash_access") or [])[0]
            targets = {CODE + sym["st_value"]: name for name in self.extra_stubs
                       for sym in symbols.get_symbol_by_name(name) or []
                       if sym["st_shndx"] == selected["st_shndx"]}
            for pc in range(self.start, self.start + selected["st_size"], 4):
                word, = struct.unpack("<I", self.uc.mem_read(pc, 4))
                if word & 0xfc000000 != 0x94000000:
                    continue
                delta = word & 0x03ffffff
                if delta & 0x02000000:
                    delta -= 0x04000000
                if pc + delta*4 in targets:
                    stub = STUB+0xc00+4*len(self.stubs)
                    self.stubs[stub] = targets[pc+delta*4]
                    self.uc.mem_write(stub, struct.pack("<I", 0xd65f03c0))
                    self.uc.mem_write(pc, struct.pack("<I", 0x94000000 | (((stub-pc) >> 2) & 0x03ffffff)))

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y, z = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(3))
        result = 0
        if name == "_printk":
            pass
        elif name == "__stack_chk_fail":
            raise ValueError("Stack check failed")
        elif name == "memset":
            if z > 256:
                raise ValueError("Unexpected memset")
            uc.mem_write(x, bytes([y & 255])*z)
            result = x
        elif name == "syna_tcm_identify":
            assert x == TCM and bytes(uc.mem_read(y, 48)) == bytes(48)
            self.calls.append((name, z & 0xffffffff))
            put(uc, y+1, "<B", self.case["id_mode"])
            put(uc, TCM+9, "<B", self.case["mode"])
            result = self.case["identify_result"]
        elif name == "syna_tcm_switch_fw_mode":
            assert x == TCM
            self.calls.append((name, y & 255, z & 0xffffffff))
            put(uc, TCM+9, "<B", self.case["switched_mode"])
            result = self.case["switch_result"]
        elif name == "syna_tcm_get_boot_info":
            assert x == TCM and y == TCM+0xe0
            self.calls.append((name, z & 0xffffffff))
            result = self.case["boot_result"]
            if result >= 0:
                put(uc, y, "<B", self.case["version"])
                put(uc, y+4, "<BHH", self.case["write_words"], self.case["erase_words"],
                    self.case["payload"])
                put(uc, y+20, "<B", 3)
        else:
            raise ValueError("Unexpected service " + name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run_case(self, case):
        uc = self.uc
        self.case, self.calls = case, []
        uc.mem_write(TCM, bytes(0x3000))
        uc.mem_write(ACCESS, bytes([0xcc])*0x90)
        put(uc, TCM+0x38, "<I", case["max_write"])
        if case["colon"] is not None:
            i = case["colon"]
            put(uc, TCM+0x82+i, "<B", ord(":"))
            put(uc, TCM+0x85+i, "<B", case["feature"])
        for reg, value in ((arm.UC_ARM64_REG_X0, TCM if case.get("present", True) else 0),
                           (arm.UC_ARM64_REG_X1, ACCESS if case["access"] else 0),
                           (arm.UC_ARM64_REG_X2, 17), (arm.UC_ARM64_REG_X3, 23),
                           (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK+0xfff0)):
            uc.reg_write(reg, value)
        uc.emu_start(self.start, STOP, count=10000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Flash setup did not return")
        return (uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.calls.copy(),
                bytes(uc.mem_read(ACCESS, 0x90)), bytes(uc.mem_read(TCM+0xe0, 0x20)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        p.add_argument("--"+name, type=Path, required=True)
    a = p.parse_args()
    stock, candidate = (FlashAccess(path) for path in (a.stock, a.candidate))
    base = dict(access=True, id_mode=0, mode=11, switched_mode=11, identify_result=0,
                switch_result=0, boot_result=0, colon=None, feature=0, max_write=0,
                version=3, write_words=4, erase_words=8, payload=12)
    cases = []
    for access, id_mode, mode, switched_mode, identify, switch, boot in itertools.product(
            (False, True), (0, 1, 2), (1, 11), (1, 11), (-5, 0, 1), (-5, 0), (-5, 0, 1)):
        cases.append(dict(base, access=access, id_mode=id_mode, mode=mode, switched_mode=switched_mode,
                          identify_result=identify, switch_result=switch, boot_result=boot))
    for colon, feature, maximum, version, write, erase, payload in itertools.product(
            (None, 0, 5, 12), (0, 0x20), (0, 3, 8, 100), (1, 3), (0, 1, 4, 255),
            (0, 1, 0x1234), (0, 1, 0x1234)):
        cases.append(dict(base, colon=colon, feature=feature, max_write=maximum, version=version,
                          write_words=write, erase_words=erase, payload=payload))
    failed, examples = 0, []
    for case in cases:
        old, new = stock.run_case(case), candidate.run_case(case)
        if old != new:
            failed += 1
            if len(examples) < 5:
                examples.append(dict(case=case, stock=str(old), candidate=str(new)))
    # Stock traps for late separators and calls identify on a null device.
    # Check the guarded candidate without executing those stock paths.
    result, calls, _, _ = candidate.run_case(dict(base, present=False))
    assert result == 0xffffff0f and calls == []
    safety_cases = 1
    for colon in (13, 14, 15):
        result, calls, _, _ = candidate.run_case(dict(base, colon=colon, feature=0x20))
        assert result == 0xffffffea and calls == [("syna_tcm_identify", 17)]
        safety_cases += 1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=len(cases), passed=len(cases)-failed, match=not failed,
                          invalid_input_safety_cases=safety_cases,
                          examples=examples, device_access=False,
                          scope="Mocked identification, mode switch and boot data. Invalid pointers and late separators are excluded on stock."),
                     indent=2))
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
