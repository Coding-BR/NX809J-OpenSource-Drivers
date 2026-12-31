#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the USB-C audio swap helper with mocked device and switch services."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from test_machine_index import (CODE, INPUT, STACK, STOP, SERVICES, STOCK_SHA,
                                Runner, load_function, arm)


def field_addresses(path, function, runner):
    """Find the two data fields referenced by the helper's load relocations."""
    with path.open("rb") as f:
        elf = ELFFile(f)
        sym = elf.get_section_by_name(".symtab").get_symbol_by_name(function)[0]
        start, size, idx = sym["st_value"], sym["st_size"], sym["st_shndx"]
        bases = {name: base for base, data, name in runner.sections}
        result = {}
        for rels in elf.iter_sections():
            if rels["sh_type"] != "SHT_RELA" or rels["sh_info"] != idx:
                continue
            table = elf.get_section(rels["sh_link"])
            for rel in rels.iter_relocations():
                if not start <= rel["r_offset"] < start + size or rel["r_info_type"] not in (278, 285):
                    continue
                target = table.get_symbol(rel["r_info_sym"])
                sec = elf.get_section(target["st_shndx"])
                if sec.name != ".data":
                    raise ValueError("Unexpected field section")
                result[rel["r_info_type"]] = bases[sec.name] + target["st_value"] + rel["r_addend"]
        if set(result) != {278, 285}:
            raise ValueError("Could not identify both switch configuration fields")
        return result[278], result[285]


class SwapRunner(Runner):
    def __init__(self, image):
        self.events = []
        self.result = 0
        super().__init__(image)

    def service(self, uc, pc, size, unused):
        x0, x1, x2 = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
        if pc == SERVICES + 32:
            self.events.append(("log", self.cstring(x0).decode(), self.cstring(x1).decode(), x2 & 1))
            value = 0
        elif pc == SERVICES + 48:
            self.events.append(("switch", x0 & 0xffffffff, x1 & 0xffffffff))
            value = self.result & 0xffffffff
        else:
            raise AssertionError("Unexpected service")
        uc.reg_write(arm.UC_ARM64_REG_X0, value)

    def run_case(self, fields, has_handle, hsj, analog, active, result):
        uc = self.uc
        hsj_addr, analog_addr = fields
        uc.mem_write(hsj_addr, bytes([hsj]))
        uc.mem_write(analog_addr, struct.pack("<I", analog))
        # Model component -> card -> driver data -> USB switch handle.
        component, card, pdata = INPUT, INPUT + 0x400, INPUT + 0x800
        for addr, value in ((component + 0x20, card), (card + 0x310, pdata),
                            (pdata + 0x48, 1 if has_handle else 0)):
            uc.mem_write(addr, struct.pack("<Q", value))
        self.events, self.result = [], result
        uc.reg_write(arm.UC_ARM64_REG_X0, component)
        uc.reg_write(arm.UC_ARM64_REG_X1, active)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 0xff0)
        uc.emu_start(CODE, STOP, count=300)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise AssertionError("Helper did not return")
        return uc.reg_read(arm.UC_ARM64_REG_X0) & 0xffffffff, self.events


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "output"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    if hashlib.sha256(a.stock.read_bytes()).hexdigest() != STOCK_SHA:
        raise SystemExit("Unexpected stock module")
    name = "msm_usbc_swap_gnd_mic"
    paths = (a.stock, a.candidate)
    runners = [SwapRunner(load_function(path, name)) for path in paths]
    fields = [field_addresses(path, name, runner) for path, runner in zip(paths, runners)]
    cases = []
    for handle in (False, True):
        for hsj in (0, 1):
            for analog in (0, 1):
                for active in (0, 1):
                    for result in (-5, 0, 1):
                        args = handle, hsj, analog, active, result
                        old, new = [r.run_case(f, *args) for r, f in zip(runners, fields)]
                        if old != new:
                            raise AssertionError(f"{args}: {old=} {new=}")
                        cases.append(args)
    report = {"stock_sha256": STOCK_SHA, "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
              "compared_cases": len(cases), "scope": "USB-C swap helper only. Device fields, logging and switch service are simulated."}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
