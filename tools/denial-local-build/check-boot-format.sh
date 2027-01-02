#!/usr/bin/env bash
# Offline format check only. The temporary image has no firmware or modules.
set -euo pipefail
test -f /out/release-nx809j/artifacts/Image
ln -sf /tools/avb/avbtool.py /usr/local/bin/avbtool
ln -sf /tools/mkbootimg/unpack_bootimg.py /usr/local/bin/unpack_bootimg
mkdir -p /out/diagnostics/boot-format
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cd /src/linux-perpetua
python3 devices/boot/android-gki boot /published/boot.img \
    /out/release-nx809j/artifacts/Image "$tmp/boot.img" "$tmp/evidence" \
    > /out/diagnostics/boot-format/result.json
cp "$tmp/evidence/boot-verification.txt" "$tmp/evidence/boot-header.txt" /out/diagnostics/boot-format/
printf 'Offline format test only. The temporary image has no modules or firmware and was discarded.\n' \
    > /out/diagnostics/boot-format/README.txt
