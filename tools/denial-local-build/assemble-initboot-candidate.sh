#!/usr/bin/env bash
# Offline experiment. No device access and no private SSH keys are used.
set -euo pipefail
out=${CANDIDATE_DIR:-/out/diagnostics/boot-candidate}
test -f "$out/NOT-FLASHABLE.txt"
test ! -e "$out/init_boot-unverified.img"
ln -sf /tools/avb/avbtool.py /usr/local/bin/avbtool
ln -sf /tools/mkbootimg/unpack_bootimg.py /usr/local/bin/unpack_bootimg
ln -sf /tools/mkbootimg/mkbootimg.py /usr/local/bin/mkbootimg
export PHONEWAVE_VAULT=${PHONEWAVE_INIT_VAULT:-/reference/init-vault} PHONEWAVE_KERNEL=/src/linux-perpetua
git config --global --add safe.directory /src/phonewave
cd /src/phonewave
image/init-boot "$out/init_boot-unverified.img.partial"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
ln -s "$out/init_boot-unverified.img.partial" "$tmp/init_boot.img"
avbtool verify_image --image "$tmp/init_boot.img" > "$out/init_boot-verification.txt"
mv "$out/init_boot-unverified.img.partial" "$out/init_boot-unverified.img"
sha256sum "$out/init_boot-unverified.img" > "$out/init_boot.sha256"
