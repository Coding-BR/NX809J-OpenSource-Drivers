#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Execute both ARM64 lpg_calc_freq implementations and check PWM timer settings."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_PROT_READ, UC_PROT_EXEC
from unicorn import arm64_const as arm

TEXT, DATA, STACK, STOP = 0x100000, 0x200000, 0x300000, 0x400000
NSEC = 1_000_000_000
U64_MAX = (1 << 64) - 1
DIVIDERS = (1, 3, 5, 6)
TYPES = {0x0b: "pwm", 0x0c: "hi_res_pwm"}


def inputs(subtype):
    clocks = (1024, 32768, 19200000)
    if subtype == 0x0c:
        return clocks + (76800000,), tuple(range(8, 16))
    return clocks, (6, 9)


def timer_settings(subtype):
    """Enumerate all realizable settings, including each prescaler exponent."""
    clocks, bits = inputs(subtype)
    for index, width in enumerate(bits):
        for clock, rate in enumerate(clocks, 1):
            for divider, factor in enumerate(DIVIDERS):
                ticks = ((1 << width) - 1) * factor
                periods = tuple(((ticks << exp) * NSEC + rate - 1) // rate
                                for exp in range(8))
                yield clock, divider, index, rate, periods


def expected(request, maximum, table):
    limited = min(request, maximum)
    best_error = 0xffffffff
    best = None
    for clock, divider, index, rate, periods in table:
        # Match the kernel's u64 multiplication and u32 error even on long periods.
        budget = ((limited * rate) & U64_MAX) // rate
        for exp in reversed(range(8)):
            actual = periods[exp]
            if actual <= budget:
                error = (limited - actual) & 0xffffffff
                if error < best_error:
                    best = (actual, clock, divider, exp, index)
                    best_error = error
                break
    return best


class Calculator:
    def __init__(self, path):
        self.uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
        self.uc.mem_map(DATA, 4096)
        self.uc.mem_map(STACK, 4096)
        with path.open("rb") as f:
            elf = ELFFile(f)
            if elf["e_machine"] != "EM_AARCH64" or not elf.little_endian:
                raise ValueError("Expected a little-endian ARM64 module")
            syms = elf.get_section_by_name(".symtab")
            fn, = syms.get_symbol_by_name("lpg_calc_freq")
            section = elf.get_section(fn["st_shndx"])
            start = fn["st_value"]
            end = start + fn["st_size"]
            code = bytearray(section.data()[start:end])
            mapped = {}
            for rels in elf.iter_sections():
                if rels["sh_type"] != "SHT_RELA" or rels["sh_info"] != fn["st_shndx"]:
                    continue
                table = elf.get_section(rels["sh_link"])
                for rel in rels.iter_relocations():
                    if not start <= rel["r_offset"] < end:
                        continue
                    sym = table.get_symbol(rel["r_info_sym"])
                    idx = sym["st_shndx"]
                    src = elf.get_section(idx)
                    if not src.name.startswith(".rodata"):
                        raise ValueError(f"Unexpected constant section {src.name}")
                    if idx not in mapped:
                        base = 0x1000000 + idx * 0x100000
                        self.uc.mem_map(base, (src.data_size + 4095) & -4096, UC_PROT_READ)
                        self.uc.mem_write(base, src.data())
                        mapped[idx] = base
                    address = mapped[idx] + sym["st_value"] + rel["r_addend"]
                    offset = rel["r_offset"] - start
                    word, = struct.unpack_from("<I", code, offset)
                    if rel["r_info_type"] == 275:  # R_AARCH64_ADR_PREL_PG_HI21
                        delta = (address >> 12) - ((TEXT + offset) >> 12)
                        word = ((word & ~0x60ffffe0) | ((delta & 3) << 29)
                                | (((delta >> 2) & 0x7ffff) << 5))
                    elif rel["r_info_type"] == 277:  # R_AARCH64_ADD_ABS_LO12_NC
                        word = (word & ~0x3ffc00) | ((address & 4095) << 10)
                    else:
                        raise ValueError(f"Unhandled relocation {rel['r_info_type']}")
                    struct.pack_into("<I", code, offset, word)
            self.uc.mem_map(TEXT, (len(code) + 4095) & -4096, UC_PROT_READ | UC_PROT_EXEC)
            self.uc.mem_write(TEXT, bytes(code))
        self.initial = self.uc.context_save()

    def run(self, subtype, period):
        uc = self.uc
        uc.context_restore(self.initial)
        # NX809J ARM64 struct lpg_channel with guards around the five outputs.
        original = bytearray([0xa5] * 128)
        struct.pack_into("<I", original, 0x14, subtype)
        uc.mem_write(DATA, bytes(original))
        uc.reg_write(arm.UC_ARM64_REG_X0, DATA)
        uc.reg_write(arm.UC_ARM64_REG_X1, period)
        uc.reg_write(arm.UC_ARM64_REG_SP, STACK + 4096)
        uc.reg_write(arm.UC_ARM64_REG_X30, STOP)
        uc.emu_start(TEXT, STOP, count=50000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise RuntimeError("lpg_calc_freq did not return within the instruction budget")
        ret = uc.reg_read(arm.UC_ARM64_REG_W0)
        if ret & 0x80000000:
            ret -= 1 << 32
        channel = uc.mem_read(DATA, len(original))
        if ret:
            if channel != original:
                raise ValueError("Channel changed on error")
            return (ret, None)
        if channel[:0x30] != original[:0x30] or channel[0x48:] != original[0x48:]:
            raise ValueError("Non-timer channel fields changed")
        return (0, struct.unpack_from("<QIIII", channel, 0x30))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = (Calculator(path) for path in (args.stock, args.candidate))
    report = {"stock_sha256": hashlib.sha256(args.stock.read_bytes()).hexdigest(),
              "candidate_sha256": hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
              "function": "lpg_calc_freq", "match": True, "case_count": 0,
              "settings_order": ["period_ns", "clock_index", "divider_index",
                                 "exponent", "resolution_index"],
              "coverage": {}, "failures": []}
    for subtype, name in TYPES.items():
        table = tuple(timer_settings(subtype))
        clocks, bits = inputs(subtype)
        minimum = min(row[-1][0] for row in table)
        maximum = (1 << bits[-1]) * max(DIVIDERS) * 128 * NSEC // min(clocks)
        examples = {0, minimum - 1, minimum, 1_000_000, maximum, maximum + 1, U64_MAX}
        periods = examples | {1, 10_000, NSEC, maximum - 1, minimum + 1}
        # Both sides of each achievable period, plus u32 and u64 wrap boundaries.
        edges = {value for row in table for value in row[-1]}
        edges.update([1 << 32, *(U64_MAX // rate + 1 for rate in clocks)])
        periods.update(edge + d for edge in edges if edge <= maximum for d in (-1, 0, 1))
        coverage = {"case_count": len(periods), "minimum_ns": minimum,
                    "clamp_ns": maximum, "samples": []}
        report["coverage"][name] = coverage
        for request in sorted(periods):
            reference = (-22, None) if request < minimum else (0, expected(request, maximum, table))
            old, new = (calc.run(subtype, request) for calc in (stock, candidate))
            report["case_count"] += 1
            if old != new or old != reference:
                report["match"] = False
                if len(report["failures"]) < 5:
                    report["failures"].append({"type": name, "requested_ns": request,
                                               "stock": old, "candidate": new, "expected": reference})
            if request in examples:
                coverage["samples"].append({"requested_ns": request, "return": old[0],
                                            "settings": old[1]})
    print(json.dumps(report, indent=2))
    if not report["match"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
