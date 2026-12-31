#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Create a local, hash-checked TWRP plan. Never connects to a device."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("base", "provider", "consumer", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--base-vendor-sha256", required=True)
    p.add_argument("--base-vbmeta-sha256", required=True)
    a = p.parse_args()
    if sha(a.base / "vendor_dlkm.img") != a.base_vendor_sha256 or \
       sha(a.base / "vbmeta.img") != a.base_vbmeta_sha256:
        raise SystemExit("Base does not match the verified device")
    a.output.mkdir(parents=True, exist_ok=False)
    hashes = {}
    for stage in ("base", "provider", "consumer"):
        folder = getattr(a, stage)
        for partition in ("vendor_dlkm", "vbmeta"):
            src = folder / (partition + ".img")
            dest = a.output / (stage + "-" + partition + ".img")
            shutil.copyfile(src, dest)
            hashes[dest.name] = sha(dest)
    header = """#!/sbin/sh
set -eu
D=$(dirname "$0")
V=/dev/block/mapper/vendor_dlkm_a
M=/dev/block/by-name/vbmeta_a
check() {
  actual=$(sha256sum "$1" | cut -d ' ' -f 1)
  [ "$actual" = "$2" ] || { echo "HASH FAILED: $1"; return 1; }
}
sizes() {
  [ "$(getprop ro.twrp.version)" = 3.7.1_16-ZTE-SM88XX ] || return 1
  [ "$(getprop ro.boot.slot_suffix)" = _a ] || return 1
  case "$(getprop ro.boot.snapshot_merge_status)" in ""|none) ;; *) return 1;; esac
  [ -b "$V" ] && [ -b "$M" ] || return 1
  vdev=$(basename "$(readlink -f "$V")")
  mdev=$(basename "$(readlink -f "$M")")
  [ "$(cat "/sys/class/block/$vdev/dm/name")" = vendor_dlkm_a ] || return 1
  grep -qx 'PARTNAME=vbmeta_a' "/sys/class/block/$mdev/uevent" || return 1
  unmounted "$vdev" && unmounted "$mdev" || return 1
  [ "$(blockdev --getsize64 "$V")" = 27422720 ] &&
  [ "$(blockdev --getsize64 "$M")" = 65536 ] &&
  [ "$(blockdev --getro "$V")" = 0 ] &&
  [ "$(blockdev --getro "$M")" = 0 ]
}
unmounted() {
  block=$1
  dev=$(cat "/sys/class/block/$block/dev") || return 1
  for mounts in /proc/self/mountinfo /proc/1/mountinfo; do
    if grep -F " $dev " "$mounts" >/dev/null; then
      echo "MOUNTED: $block"
      return 1
    fi
  done
  for holder in /sys/class/block/"$block"/holders/*; do
    [ -e "$holder" ] || continue
    unmounted "$(basename "$holder")" || return 1
  done
}
"""
    def checks(stage):
        return (f'check "$D/{stage}-vendor_dlkm.img" "{hashes[stage + "-vendor_dlkm.img"]}"\n'
                f'check "$D/{stage}-vbmeta.img" "{hashes[stage + "-vbmeta.img"]}"\n')
    def current(stage):
        return (f'check "$V" "{hashes[stage + "-vendor_dlkm.img"]}"\n'
                f'check "$M" "{hashes[stage + "-vbmeta.img"]}"\n')
    def write(stage):
        return (f'dd if="$D/{stage}-vendor_dlkm.img" of="$V" bs=1048576 conv=fsync\n'
                f'dd if="$D/{stage}-vbmeta.img" of="$M" bs=65536 conv=fsync\n'
                'sync\n' + current(stage))
    for stage in ("base", "provider"):
        script = header + 'sizes\n' + checks(stage) + 'failed=0\n'
        script += (f'dd if="$D/{stage}-vendor_dlkm.img" of="$V" bs=1048576 conv=fsync || failed=1\n'
                   f'dd if="$D/{stage}-vbmeta.img" of="$M" bs=65536 conv=fsync || failed=1\n'
                   'sync || failed=1\n')
        script += current(stage)
        script += f'[ "$failed" = 0 ]\necho "RESTORED {stage}"\n'
        (a.output / ("restore-" + stage + ".sh")).write_text(script)
    for stage, previous in (("provider", "base"), ("consumer", "provider")):
        script = header + 'sizes\n' + checks(stage) + checks(previous) + current(previous)
        script += f"""started=0
rollback() {{
  rc=$?
  trap - EXIT HUP INT TERM
  if [ "$started" = 1 ]; then
    echo "Write failed. Restoring {previous}."
    sh "$D/restore-{previous}.sh" || echo "RESTORE FAILED - use TWRP manually"
  fi
  exit "$rc"
}}
trap rollback EXIT
trap 'exit 1' HUP INT TERM
started=1
"""
        script += write(stage) + f'started=0\ntrap - EXIT HUP INT TERM\necho "APPLIED {stage}"\n'
        (a.output / ("apply-" + stage + ".sh")).write_text(script)
    (a.output / "manifest.json").write_text(json.dumps(hashes, indent=2) + "\n")


if __name__ == "__main__":
    main()
