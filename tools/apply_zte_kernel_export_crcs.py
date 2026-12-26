#!/usr/bin/env python3
"""Write a separate diagnostic symvers with CRCs verified from a boot image."""
import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--symvers", type=Path, required=True)
    parser.add_argument("--kernel-crcs", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.resolve() == args.symvers.resolve() or args.output.exists():
        parser.error("Output must be a new file")
    selected = json.loads(args.kernel_crcs.read_text())["selected"]
    lines = args.symvers.read_text().splitlines()
    found = set()
    for index, line in enumerate(lines):
        fields = line.split("\t")
        if len(fields) < 4:
            raise SystemExit("Expected tab-separated symvers")
        name = fields[1]
        if name not in selected:
            continue
        if name in found or fields[3] != selected[name]["class"]:
            raise SystemExit(f"Duplicate or export class mismatch: {name}")
        crc = selected[name]["crc"]
        if len(crc) != 10 or not crc.startswith("0x"):
            raise SystemExit(f"Invalid CRC: {name}")
        int(crc, 16)
        fields[0] = crc
        lines[index] = "\t".join(fields)
        found.add(name)
    if found != set(selected):
        raise SystemExit(f"Missing symbols: {sorted(set(selected) - found)}")
    with args.output.open("x") as output:
        output.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
