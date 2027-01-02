#!/usr/bin/env bash
# Offline experiment. Never writes a device. Output is NOT approved for flashing.
set -euo pipefail
release=/out/release-nx809j
reference=/reference/root/7.4.0-devices688-nx809j
out=/out/diagnostics/boot-candidate
test -f "$release/manifest.json"
test -d "$reference/firmware"
test ! -e "$out"
mkdir -p "$out"
printf 'UNVERIFIED. Do not flash. Firmware and header come from the published boot-688 reference.\n' > "$out/NOT-FLASHABLE.txt"
ln -sf /tools/avb/avbtool.py /usr/local/bin/avbtool
ln -sf /tools/mkbootimg/unpack_bootimg.py /usr/local/bin/unpack_bootimg
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir "$tmp/device"
cp -a "$reference/firmware" "$tmp/device/"
cp -a /src/phonewave/devices/nx809j/boot/tail/. "$tmp/device/"
cd /src/phonewave
image/boot-tail "$release" "$tmp/device" "$tmp/tail.erofs"
fsck.erofs "$tmp/tail.erofs"
python3 /src/linux-perpetua/devices/boot/android-gki boot /published/boot.img \
    "$release/artifacts/Image" "$out/candidate-unverified.img.partial" --tail "$tmp/tail.erofs" \
    > "$out/format-result.json"
mv "$out/candidate-unverified.img.partial" "$out/candidate-unverified.img"
printf 'Offline candidate assembled. Hardware compatibility is unverified.\n'
