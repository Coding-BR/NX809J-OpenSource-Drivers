#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify the SAFG tick registration before NBIA initialization in ARM64 code."""
import argparse
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile
from test_sched_walt_nbia_emulation import ARGS, STOCK_SHA256, Image, arm, digest


def start_after_mvp(path, image):
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        table = elf.get_section_by_name(".symtab")
        func = table.get_symbol_by_name("walt_init")[0]
        offsets = []
        for section in elf.iter_sections():
            if section["sh_type"] != "SHT_RELA" or section["sh_info"] != func["st_shndx"]:
                continue
            for rel in section.iter_relocations():
                offset = rel["r_offset"] - func["st_value"]
                if (0 <= offset < func["st_size"] and rel["r_info_type"] == 283
                        and table.get_symbol(rel["r_info_sym"]).name == "walt_mvp_lock_ordering_init"):
                    offsets.append(offset)
        if len(offsets) != 1:
            raise ValueError("Expected one WALT initialization call")
    return image.symbols["walt_init"] + offsets[0] + 4


class InitImage(Image):
    def stub(self, uc, pc, external):
        name = external.get(pc)
        if name == "tracepoint_probe_register":
            self.registrations.append(tuple(uc.reg_read(r) for r in ARGS[:3]))
            uc.reg_write(ARGS[0], self.registration_result)
            uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_LR))
        else:
            super().stub(uc, pc, external)

    def run_registration(self, path, result):
        self.registrations = []
        self.registration_result = result
        tick = self.stubs["__tracepoint_android_vh_scheduler_tick"]
        self.uc.reg_write(arm.UC_ARM64_REG_SP, 0x700ff000)
        self.uc.reg_write(arm.UC_ARM64_REG_X19, tick)
        self.uc.emu_start(start_after_mvp(path, self), self.symbols["nbia_init"], count=200)
        if self.uc.reg_read(arm.UC_ARM64_REG_PC) != self.symbols["nbia_init"]:
            raise ValueError("NBIA initialization was not reached")
        expected = [(tick, self.symbols["safg_sau_update_tick_handler"], 0)]
        return self.registrations == expected


def compare(stock, candidate):
    images = InitImage(stock), InitImage(candidate)
    failures = []
    for label, image, path in zip(("stock", "candidate"), images, (stock, candidate)):
        for result in (0, 0xffffffea):
            if not image.run_registration(path, result):
                failures.append({"image": label, "registration_result": result})
    return {"stock_sha256": digest(stock), "candidate_sha256": digest(candidate), "cases": 4,
            "failures": failures, "passed": not failures,
            "scope": "Emulated WALT initialization segment after MVP setup. Trace registration is stubbed "
                     "with success and failure; NBIA entry is observed without executing it."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    if digest(args.stock) != STOCK_SHA256:
        raise SystemExit("Unexpected stock hash")
    report = compare(args.stock, args.candidate)
    output = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.report:
        args.report.write_text(output)
    print(output, end="")
    raise SystemExit(0 if report["passed"] else 1)


if __name__ == "__main__":
    main()
