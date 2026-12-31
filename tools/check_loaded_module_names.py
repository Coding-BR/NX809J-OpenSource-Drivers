#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare live module names with the saved active-slot inventory, read-only."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--adb", default="adb")
    p.add_argument("--inventory", type=Path, default=ROOT / "validation/device-module-inventory.json")
    p.add_argument("--output", type=Path, default=ROOT / "validation/device-loaded-names-check.json")
    args = p.parse_args()

    def read(command):
        return subprocess.check_output([args.adb, "shell", command], text=True).strip()

    model = read("getprop ro.product.model")
    slot = read("getprop ro.boot.slot_suffix")
    if model != "NX809J" or slot != "_a" or read("getprop sys.boot_completed") != "1":
        raise SystemExit("Expected a booted NX809J on slot A")
    kernel = read("uname -r")
    live = {line.split()[0].replace("-", "_") for line in read("cat /proc/modules").splitlines()
            if line.split()}
    raw = args.inventory.read_bytes()
    saved = json.loads(raw)
    previous = {name for name, entry in saved["modules"].items() if entry["loaded"]}
    previous.update(saved["loaded_without_file"])
    digest = hashlib.sha256(("\n".join(sorted(live)) + "\n").encode()).hexdigest()
    report = dict(collected_at_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                  model=model, slot=slot, kernel=kernel, loaded_names=len(live),
                  previous_loaded_names=len(previous), same_names=live == previous,
                  added=sorted(live - previous), removed=sorted(previous - live),
                  loaded_names_sha256=digest, inventory_sha256=hashlib.sha256(raw).hexdigest(),
                  scope="Names in /proc/modules only. File hashes and boot images were not reread.")
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("loaded_names", "same_names", "added", "removed")}))
    if live != previous:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
