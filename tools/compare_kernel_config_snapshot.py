#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare a saved device config.gz with a local kernel .config."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import re


def parse_config(text):
    result = {}
    for line in text.splitlines():
        value = re.fullmatch(r"(CONFIG_\w+)=(.*)", line)
        disabled = re.fullmatch(r"# (CONFIG_\w+) is not set", line)
        if value:
            result[value[1]] = value[2]
        elif disabled:
            result[disabled[1]] = "n"
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--device-gzip", type=Path, required=True)
    p.add_argument("--local", type=Path, required=True)
    a = p.parse_args()
    compressed, local = a.device_gzip.read_bytes(), a.local.read_bytes()
    device = gzip.decompress(compressed)
    d, l = parse_config(device.decode()), parse_config(local.decode())
    differences = {k: {"device": d.get(k), "local": l.get(k)}
                   for k in sorted(d.keys() | l.keys()) if d.get(k) != l.get(k)}
    digest = lambda b: hashlib.sha256(b).hexdigest()
    print(json.dumps({
        "device_gzip_sha256": digest(compressed), "device_config_sha256": digest(device),
        "local_config_sha256": digest(local), "device_options": len(d), "local_options": len(l),
        "differences": differences,
        "scope": "Textual configuration comparison only. Missing options are distinct from disabled options."
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
