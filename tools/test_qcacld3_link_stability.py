#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Measure a bounded ping to the current Wi-Fi gateway without changing settings."""
import argparse
from datetime import datetime, timezone
import ipaddress
import json
from pathlib import Path
import re
import shlex
import struct
import subprocess

COUNTERS = ("rx_errors", "tx_errors", "rx_dropped", "tx_dropped")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adb", default="adb")
    parser.add_argument("--expected-build-id", required=True)
    parser.add_argument("--count", type=int, default=60)
    parser.add_argument("--target", help="Optional IPv4 address on the wlan0 subnet")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not 2 <= args.count <= 300:
        parser.error("count must be between 2 and 300")

    def shell(*command, timeout=30):
        return subprocess.run([args.adb, "shell", shlex.join(command)], check=True,
                              capture_output=True, text=True, timeout=timeout).stdout.replace("\r", "")

    def identity():
        note = subprocess.run(
            [args.adb, "exec-out", "cat",
             "/sys/module/qca_cld3_peach_v2/notes/.note.gnu.build-id"],
            check=True, capture_output=True, timeout=20).stdout
        if len(note) < 16 or note[12:16] != b"GNU\0" or struct.unpack_from("<III", note) != (4, len(note)-16, 3):
            raise SystemExit("Cannot verify the loaded module build ID")
        return note[16:].hex()

    def snapshot():
        counts = {}
        for counter in COUNTERS:
            counts[counter] = int(shell("cat", "/sys/class/net/wlan0/statistics/" + counter).strip())
        link = shell("iw", "dev", "wlan0", "link")
        match = re.search(r"^\s*freq: (\d+)$", link, re.M)
        return {"frequency_mhz": int(match[1]) if match else None, "counters": counts}

    if shell("getprop", "ro.product.device").strip() != "NX809J":
        raise SystemExit("Expected NX809J")
    before_id = identity()
    if before_id != args.expected_build_id:
        raise SystemExit("Loaded module differs from expected build ID")
    if args.target:
        target = ipaddress.IPv4Address(args.target)
        addresses = re.findall(r"\binet (\d+\.\d+\.\d+\.\d+/\d+)",
                               shell("ip", "-o", "-4", "addr", "show", "wlan0"))
        if not any(target in ipaddress.IPv4Interface(a).network for a in addresses):
            raise SystemExit("Target is outside the wlan0 subnet")
    else:
        routes = shell("ip", "-4", "route", "show", "table", "all", "dev", "wlan0")
        gateways = [line.split()[2] for line in routes.splitlines()
                    if line.split()[:2] == ["default", "via"]]
        if len(gateways) != 1:
            raise SystemExit("Expected exactly one Wi-Fi IPv4 gateway")
        target = ipaddress.IPv4Address(gateways[0])
    gateway = str(target)
    before = snapshot()
    if before["frequency_mhz"] is None:
        raise SystemExit("Wi-Fi is not connected")
    output = shell("ping", "-q", "-I", "wlan0", "-c", str(args.count), "-i", "1",
                   "-W", "2", gateway, timeout=args.count + 30)
    after = snapshot()
    after_id = identity()
    stats = re.search(r"(\d+) packets transmitted, (\d+) received, ([0-9.]+)% packet loss", output)
    rtt = re.search(r"(?:rtt|round-trip) min/avg/max/(?:mdev|stddev) = ([0-9./]+) ms", output)
    if not stats:
        raise SystemExit("Cannot parse ping summary")
    transmitted, received, loss = int(stats[1]), int(stats[2]), float(stats[3])
    deltas = {key: after["counters"][key] - before["counters"][key] for key in COUNTERS}
    passed = (before_id == after_id and transmitted == received == args.count and loss == 0
              and all(delta == 0 for delta in deltas.values())
              and before["frequency_mhz"] == after["frequency_mhz"])
    report = {
        "collected_at_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "Wi-Fi local ICMP with before and after interface counters",
        "build_id_before": before_id, "build_id_after": after_id,
        "before": before, "after": after, "counter_deltas": deltas,
        "transmitted": transmitted, "received": received, "packet_loss_percent": loss,
        "rtt_min_avg_max_mdev_ms": list(map(float, rtt[1].split("/"))) if rtt else None,
        "status": "PASS" if passed else "CHECK",
        "limitations": "No continuous channel monitoring or other power states or traffic classes tested. Target address omitted.",
    }
    data = json.dumps(report, indent=2) + "\n"
    if args.output:
        args.output.write_text(data)
    else:
        print(data, end="")
    if not passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
