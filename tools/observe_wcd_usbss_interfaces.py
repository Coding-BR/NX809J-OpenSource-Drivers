#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Read current USB, Type-C, power and ALSA state without changing the device."""
import argparse
import datetime as dt
import json
from pathlib import Path
import subprocess


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--adb", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    script = r"""
printf 'usb_state=%s\n' "$(getprop sys.usb.state)"
printf 'usb_config=%s\n' "$(getprop sys.usb.config)"
for p in /sys/class/typec/port*; do
 [ -d "$p" ] || continue
 case "${p##*/}" in *-*) continue;; esac
 for f in data_role power_role port_type orientation; do
  [ ! -r "$p/$f" ] || printf 'typec.%s.%s=%s\n' "${p##*/}" "$f" "$(cat "$p/$f")"
 done
done
for p in /sys/class/power_supply/usb /sys/class/power_supply/battery; do
 [ -d "$p" ] || continue
 for f in online status type usb_type; do
  [ ! -r "$p/$f" ] || printf 'supply.%s.%s=%s\n' "${p##*/}" "$f" "$(cat "$p/$f")"
 done
done
if [ -r /proc/asound/cards ]; then
 printf 'alsa_cards_begin\n'
 cat /proc/asound/cards
 printf 'alsa_cards_end\n'
fi
"""
    raw = subprocess.check_output([str(a.adb), "shell",
        "su -c 'sh -s' <<'WCD_OBSERVE_EOF'\n" + script + "\nWCD_OBSERVE_EOF"], timeout=30)
    text = raw.decode().replace("\r", "")
    values = dict(line.split("=", 1) for line in text.splitlines() if "=" in line)
    cards = text.partition("alsa_cards_begin\n")[2].partition("alsa_cards_end")[0].strip()
    report = {"collected_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
              "values": values, "alsa_cards": cards,
              "limitations": ["Snapshot only. USB audio, analog routing, role changes, charging rate and suspend were not exercised."]}
    a.output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
