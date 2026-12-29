#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Read NX809J Wi-Fi stack identity through root ADB without modifying the device."""
import argparse
import hashlib
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import re
import struct

PROBE = r"""
printf 'root_uid\t'; id -u
printf 'device\t'; getprop ro.product.device
printf 'kernel\t'; uname -r
for m in cfg80211 mac80211 mhi; do
    printf '%s.state\t' "$m"; cat "/sys/module/$m/initstate" 2>/dev/null || echo unavailable
    printf '%s.live_note\t' "$m"
    note="/sys/module/$m/notes/.note.gnu.build-id"
    if [ -r "$note" ]; then od -An -v -tx1 "$note" | tr -d ' \n'; echo; else echo unavailable; fi
    printf '%s.disk_sha256\t' "$m"
    f="/vendor_dlkm/lib/modules/$m.ko"
    if [ -r "$f" ]; then sha256sum "$f" | cut -d' ' -f1; else echo unavailable; fi
done
printf 'wlan0.operstate\t'; cat /sys/class/net/wlan0/operstate 2>/dev/null || echo unavailable
printf 'wlan0.carrier\t'; cat /sys/class/net/wlan0/carrier 2>/dev/null || echo unavailable
"""


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--adb", default="adb")
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--stock-dir", type=Path, required=True)
    args = p.parse_args()
    result = subprocess.run([args.adb, "shell", "su -c 'sh -s'"], input=PROBE,
                            capture_output=True, text=True, check=True, timeout=30)
    values = dict(line.split("\t", 1) for line in result.stdout.replace("\r", "").splitlines())
    if values.get("root_uid") != "0" or values.get("device") != "NX809J":
        raise SystemExit("Expected NX809J with root access")
    identity = {}
    for name in ("cfg80211", "mac80211", "mhi"):
        note = values.pop(name + ".live_note", "unavailable")
        live_id = None
        if note != "unavailable":
            raw = bytes.fromhex(note)
            if len(raw) < 16 or raw[12:16] != b"GNU\0" or struct.unpack_from("<III", raw) != (4, len(raw) - 16, 3):
                raise ValueError("Unexpected GNU build ID note for " + name)
            live_id = raw[16:].hex()
        stock = args.stock_dir / (name + ".ko")
        notes = subprocess.check_output(["readelf", "-n", str(stock)], text=True)
        match = re.search(r"Build ID: ([0-9a-f]+)", notes)
        stock_id = match.group(1) if match else None
        with stock.open("rb") as stream:
            stock_sha = hashlib.file_digest(stream, "sha256").hexdigest()
        identity[name] = {"stock_sha256": stock_sha, "stock_build_id": stock_id,
                          "live_build_id": live_id,
                          "disk_matches_stock": values.get(name + ".disk_sha256") == stock_sha,
                          "live_build_id_matches_stock": live_id == stock_id if live_id and stock_id else None}
    report = {"identity": identity, "collected_at_utc": datetime.now(timezone.utc).isoformat(),
              "access": "read-only root ADB", **values}
    args.output.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
