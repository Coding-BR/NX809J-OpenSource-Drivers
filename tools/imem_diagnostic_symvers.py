#!/usr/bin/env python3
"""Collect imported symbol CRCs from local NX809J modules for a diagnostic build."""
import argparse
from pathlib import Path
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("modules", type=Path, help="Local directory of authorized .ko files")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    versions = {}
    files = sorted(args.modules.glob("*.ko"))
    if not files:
        parser.error("No .ko files found")
    for file in files:
        result = subprocess.run(["modprobe", "--dump-modversions", str(file)],
                                capture_output=True, text=True, check=True)
        for line in result.stdout.splitlines():
            crc, symbol = line.split()
            if symbol in versions and versions[symbol] != crc:
                raise ValueError(f"Conflicting CRC for {symbol}")
            versions[symbol] = crc
    if "module_layout" not in versions:
        raise ValueError("No module_layout CRC found")
    # Export types are placeholders for local diagnostics, not authoritative ABI data.
    args.output.write_text("".join(
        f"{crc}\t{name}\tvmlinux\tEXPORT_SYMBOL\t\n"
        for name, crc in sorted(versions.items())))
    print(f"{len(files)} modules, {len(versions)} unique CRCs")


if __name__ == "__main__":
    main()
