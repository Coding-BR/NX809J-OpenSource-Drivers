#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare a device kernel config with local and Kconfig-prepared configs."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import re

ASSIGN = re.compile(r"^(CONFIG_[A-Za-z0-9_]+)=(.*)$")
UNSET = re.compile(r"^# (CONFIG_[A-Za-z0-9_]+) is not set$")


def read_config(path):
    raw = path.read_bytes()
    data = gzip.decompress(raw) if raw.startswith(b"\x1f\x8b") else raw
    values = {}
    for line in data.decode("utf-8").splitlines():
        match = ASSIGN.fullmatch(line)
        unset = UNSET.fullmatch(line)
        if not match and not unset:
            continue
        key, value = (match[1], match[2]) if match else (unset[1], "n")
        if key in values:
            raise ValueError(f"Duplicate config symbol {key}")
        values[key] = value
    if not values:
        raise ValueError("No kernel configuration symbols found")
    return values, dict(file_sha256=hashlib.sha256(raw).hexdigest(),
                        text_sha256=hashlib.sha256(data).hexdigest(), symbols=len(values))


def compare(device, other):
    keys = device.keys() | other.keys()
    differences = {key: dict(device=device.get(key, "n"), other=other.get(key, "n"),
                             device_present=key in device, other_present=key in other)
                   for key in sorted(keys) if device.get(key, "n") != other.get(key, "n")}
    return dict(compared_symbols=len(keys), equal_values=len(keys)-len(differences),
                differences=differences)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device", type=Path, required=True)
    parser.add_argument("--local", type=Path, required=True)
    parser.add_argument("--prepared", type=Path, required=True)
    args = parser.parse_args()
    configs = {name: read_config(getattr(args, name)) for name in ("device", "local", "prepared")}
    result = dict(inputs={name: info for name, (_, info) in configs.items()},
                  local_comparison=compare(configs["device"][0], configs["local"][0]),
                  prepared_comparison=compare(configs["device"][0], configs["prepared"][0]),
                  scope="Kconfig values only. Absent symbols are treated as n; presence is recorded for differences.")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
