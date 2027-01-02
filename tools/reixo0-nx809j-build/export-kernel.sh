#!/usr/bin/env bash
# Export offline build artifacts. These are not flashable partition images.
set -euo pipefail
project=/work/project
release=$(cat "$project/out/kernel/include/config/kernel.release")
archive=/export/nx809j-kernel-offline.tar.gz
test -d /export
test ! -e "$archive" && test ! -e "$archive.partial"
test -f /work/reports/kernel-v1/summary.txt
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
printf '%s\n' 'Offline kernel build only. Not a boot image. Do not flash this archive.' > "$tmp/OFFLINE-ONLY.txt"
tar --exclude='*/build' --exclude='*/source' -czf "$archive.partial" \
  -C "$tmp" OFFLINE-ONLY.txt \
  -C "$project" out/kernel/arch/arm64/boot/Image out/kernel/arch/arm64/boot/Image.gz \
  out/kernel/arch/arm64/boot/dts/qcom/kaanapali-nubia-nx809j.dtb \
  out/kernel/.config out/kernel/System.map out/kernel/Module.symvers \
  "out/modules/lib/modules/$release" \
  -C /work reports/kernel-v1/summary.txt reports/kernel-v1/artifacts.sha256 \
  reports/kernel-v1/modules.sha256 reports/kernel-v1/compatible.txt reports/kernel-v1/config-selected.txt
gzip -t "$archive.partial"
mv "$archive.partial" "$archive"
(cd /export && sha256sum nx809j-kernel-offline.tar.gz > nx809j-kernel-offline.tar.gz.sha256)
