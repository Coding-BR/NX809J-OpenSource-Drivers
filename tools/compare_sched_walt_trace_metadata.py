#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare recovered WALT trace field layouts and print formats in ELF objects."""
import argparse
import hashlib
import json
from pathlib import Path

from elftools.elf.elffile import ELFFile

STOCK_SHA256 = "3303f532b1635e3997406699f65abd4e69e51e0865e1b0884995c0596d4ee81d"
EVENTS = ("safg_sau_adjust_util", "safg_update_sau_counter", "safg_sau_cnt_calc",
          "sched_nbia_task_demand_boost", "sched_nbia_task_sched_switch")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_events(path):
    result = {}
    with path.open("rb") as stream:
        elf = ELFFile(stream)
        symbols = elf.get_section_by_name(".symtab")

        def symbol_bytes(name):
            symbol = symbols.get_symbol_by_name(name)[0]
            data = elf.get_section(symbol["st_shndx"]).data()
            start = symbol["st_value"]
            return symbol, data[start:start + symbol["st_size"]]

        for name in EVENTS:
            symbol, data = symbol_bytes("trace_event_fields_" + name)
            if len(data) % 40:
                raise ValueError("Unexpected trace field layout")
            relocations = {}
            for section in elf.iter_sections():
                if section["sh_type"] != "SHT_RELA" or section["sh_info"] != symbol["st_shndx"]:
                    continue
                table = elf.get_section(section["sh_link"])
                for rel in section.iter_relocations():
                    offset = rel["r_offset"] - symbol["st_value"]
                    if not 0 <= offset < len(data):
                        continue
                    target = table.get_symbol(rel["r_info_sym"])
                    if not isinstance(target["st_shndx"], int):
                        raise ValueError("Unresolved trace field string")
                    target_section = elf.get_section(target["st_shndx"])
                    start = target["st_value"] + rel["r_addend"]
                    relocations[offset] = target_section.data()[start:].split(b"\0", 1)[0].decode()
            fields = []
            for offset in range(0, len(data), 40):
                fields.append({"type": relocations.get(offset), "name": relocations.get(offset + 8),
                               "layout_bytes": data[offset + 16:offset + 40].hex()})
            _, fmt = symbol_bytes("print_fmt_" + name)
            result[name] = {"fields": fields, "format": fmt.split(b"\0", 1)[0].decode()}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    if sha(args.stock) != STOCK_SHA256:
        raise SystemExit("Unexpected stock hash")
    stock, candidate = read_events(args.stock), read_events(args.candidate)
    events = {name: {"matches": stock[name] == candidate[name], "metadata": candidate[name]}
              for name in EVENTS}
    report = {"stock_sha256": sha(args.stock), "candidate_sha256": sha(args.candidate),
              "events": events, "passed": all(event["matches"] for event in events.values()),
              "scope": "ELF field layouts and print formats only. Runtime event delivery is unverified."}
    output = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.report:
        args.report.write_text(output)
    print(output, end="")
    raise SystemExit(0 if report["passed"] else 1)


if __name__ == "__main__":
    main()
