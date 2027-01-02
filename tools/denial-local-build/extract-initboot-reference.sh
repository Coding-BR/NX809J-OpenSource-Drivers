#!/usr/bin/env bash
set -euo pipefail
test ! -e /reference/init-vault
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 /tools/mkbootimg/unpack_bootimg.py --boot_img /mobile/init_boot.img --out "$tmp/unpacked" >/dev/null
lz4 -q -d "$tmp/unpacked/ramdisk" "$tmp/ramdisk.cpio"
mkdir -p "$tmp/files" /reference/init-vault/image/initramfs-bin
(cd "$tmp/files" && cpio -id --quiet --no-absolute-filenames bin/busybox bin/dropbearmulti < "$tmp/ramdisk.cpio")
for name in busybox dropbearmulti; do
    test -f "$tmp/files/bin/$name"
    install -m 755 "$tmp/files/bin/$name" "/reference/init-vault/image/initramfs-bin/$name"
done
sha256sum /reference/init-vault/image/initramfs-bin/*
