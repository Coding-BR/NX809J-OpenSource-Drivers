#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Read the installed BAM DMA identity without changing the device."""
import argparse
from datetime import datetime, timezone
import json
import shlex
import subprocess

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--adb", default="adb")
a = p.parse_args()
script = """set -e
echo model=$(getprop ro.product.model)
echo slot=$(getprop ro.boot.slot_suffix)
echo boot=$(getprop sys.boot_completed)
echo state=$(cat /sys/module/bam_dma/initstate)
echo module=$(sha256sum /vendor_dlkm/lib/modules/bam_dma.ko | cut -d ' ' -f 1)
echo note=$(od -An -tx1 /sys/module/bam_dma/notes/.note.gnu.build-id | tr -d ' \\n')
"""
raw = subprocess.check_output([a.adb, "shell", "su", "-c", shlex.quote(script)], text=True, timeout=60)
values = dict(line.split("=", 1) for line in raw.replace("\r", "").splitlines() if "=" in line)
prefix = "040000001400000003000000474e5500"
note = values.pop("note")
assert note.startswith(prefix) and len(note) == len(prefix) + 40
values["build_id"] = note[len(prefix):]
expected = {"model": "NX809J", "slot": "_a", "boot": "1", "state": "live",
            "module": "eece46d79f0a432064dd51418b582fd91320e70855f964f2ab5d33feb22d3a5a",
            "build_id": "68720761205618229470cfa4dec5c4e52ed8a848"}
print(json.dumps(dict(observed_utc=datetime.now(timezone.utc).isoformat(), read_only=True,
                      values=values, matches_recorded_trial=values == expected,
                      hardware_function_tested=False), indent=2))
if values != expected:
    raise SystemExit(1)
