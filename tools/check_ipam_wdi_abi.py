#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check source-generated CRC and KCFI for the two IPA WDI exports."""
import argparse
import json
from pathlib import Path
import re
import subprocess
from check_zte_misc_kcfi import prefixes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "internal-object", "client-object"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    output = subprocess.check_output(["modprobe", "--show-exports", str(args.stock)], text=True)
    stock_crcs = {name: crc for crc, name in (line.split() for line in output.splitlines())}
    result = {}
    for symbol, obj in (("ipa3_get_outstanding_buffers_wdi3", args.internal_object),
                        ("ipa_wdi_get_outstanding_buffers", args.client_object)):
        command = obj.with_name("." + obj.name + ".cmd").read_text()
        crcs = dict(re.findall(r"^#SYMVER (\S+) (0x[0-9a-f]+)$", command, re.M))
        old, new = prefixes(args.stock, [symbol])[symbol], prefixes(obj, [symbol])[symbol]
        result[symbol] = {
            "stock_crc": stock_crcs[symbol], "source_crc": crcs[symbol],
            "stock_kcfi": old, "source_kcfi": new,
            "crc_match": stock_crcs[symbol] == crcs[symbol], "kcfi_match": old == new,
        }
    print(json.dumps(result, indent=2))
    if not all(r["crc_match"] and r["kcfi_match"] for r in result.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
