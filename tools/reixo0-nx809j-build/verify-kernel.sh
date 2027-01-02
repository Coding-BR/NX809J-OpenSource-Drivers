#!/usr/bin/env bash
# Offline validation of the build outputs. No device access.
set -euo pipefail
project=/work/project
out="$project/out"
kernel="$out/kernel"
boot="$kernel/arch/arm64/boot"
dtb="$boot/dts/qcom/kaanapali-nubia-nx809j.dtb"
release=$(cat "$kernel/include/config/kernel.release")
modules="$out/modules/lib/modules/$release"
report=/work/reports/kernel-v1
test ! -e "$report" || { echo "Report already exists: $report" >&2; exit 1; }
test -s "$boot/Image" && test -s "$boot/Image.gz" && test -s "$dtb"
test -d "$modules"
mkdir -p /work/reports
tmp=$(mktemp -d /work/reports/.kernel-XXXXXX)
trap 'rm -rf -- "$tmp"' EXIT
gzip -dc "$boot/Image.gz" | cmp - "$boot/Image"
fdtget -t s "$dtb" / compatible > "$tmp/compatible.txt"
grep -q 'nubia,nx809j' "$tmp/compatible.txt"
cd "$project"
find "out/modules/lib/modules/$release" -type f -name '*.ko*' -print0 | sort -z > "$tmp/modules.list0"
count=0
while IFS= read -r -d '' module; do
  magic=$(modinfo -F vermagic "$module")
  test "${magic%% *}" = "$release" || { echo "Unexpected vermagic: $module" >&2; exit 1; }
  count=$((count + 1))
done < "$tmp/modules.list0"
test "$count" -gt 0
xargs -0 -r sha256sum < "$tmp/modules.list0" > "$tmp/modules.sha256"
rm "$tmp/modules.list0"
sha256sum out/kernel/arch/arm64/boot/Image out/kernel/arch/arm64/boot/Image.gz \
  out/kernel/arch/arm64/boot/dts/qcom/kaanapali-nubia-nx809j.dtb out/kernel/.config > "$tmp/artifacts.sha256"
grep -E '^CONFIG_(MODULES|CGROUPS|USER_NS|NET_NS|ATH12K|DRM_MSM|SND_SOC|USB_DWC3)=' \
  out/kernel/.config > "$tmp/config-selected.txt"
printf 'kernel_release=%s\nmodules_verified=%s\nimage_gzip=match\ndtb_compatible=nx809j\n' \
  "$release" "$count" > "$tmp/summary.txt"
mv "$tmp" "$report"
trap - EXIT
cat "$report/summary.txt"
