#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check local trial image hashes against both guarded scripts. Never accesses a device."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def parse_guards(path):
    text = path.read_text()
    values = {}
    for key in ("D", "OLDV", "OLDB", "NEWV", "NEWB"):
        matches = re.findall(r"^" + key + r"=([^\s]+)$", text, re.MULTILINE)
        if len(matches) != 1:
            raise ValueError(f"{path}: expected one {key} assignment")
        values[key] = matches[0]
    for key in ("OLDV", "OLDB", "NEWV", "NEWB"):
        if not re.fullmatch(r"[0-9a-f]{64}", values[key]):
            raise ValueError(f"{path}: invalid {key} hash")
    return values


def verify(preflight, write_script, restore_script, image_dir, persistent=False):
    report = json.loads(preflight.read_text())
    if report.get("status") != "LOCAL_PREFLIGHT_PASS":
        raise ValueError("A passing local preflight is required")
    expected = {
        "OLDV": report["recovery"]["vendor_dlkm.img"],
        "OLDB": report["recovery"]["vbmeta.img"],
        "NEWV": report["test"]["vendor_dlkm.img"],
        "NEWB": report["test"]["vbmeta.img"],
    }
    write, restore = parse_guards(write_script), parse_guards(restore_script)
    if write != restore:
        raise ValueError("Write and restore guards differ")
    if persistent and not write["D"].startswith("/data/local/tmp/"):
        raise ValueError("Persistent recovery directory required")
    for key, value in expected.items():
        if write[key] != value:
            raise ValueError(f"{key} does not match preflight")
    for variant in ("test", "recovery"):
        for name in ("vendor_dlkm.img", "vbmeta.img"):
            if sha256(image_dir / variant / name) != report[variant][name]:
                raise ValueError(f"{variant}/{name} does not match preflight")
    return {"status": "PASS_LOCAL_HASH_GUARDS", "directory": write["D"],
            "persistent_required": persistent, "device_access": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("preflight", "write-script", "restore-script", "image-dir"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--require-persistent", action="store_true")
    args = parser.parse_args()
    try:
        result = verify(args.preflight, args.write_script, args.restore_script,
                        args.image_dir, args.require_persistent)
    except (ValueError, KeyError, OSError) as error:
        print(error, file=sys.stderr)
        raise SystemExit(1)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
