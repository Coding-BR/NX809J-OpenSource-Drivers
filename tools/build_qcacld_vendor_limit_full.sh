#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Build in an isolated copy of the verified QCACLD source tree.
set -euo pipefail
if [[ $# != 7 ]]; then
    echo "Usage: $0 PREPARED_SOURCE KERNEL_SOURCE KERNEL_OUT CLANG_BIN SYMVERS NEW_OUTPUT JOBS" >&2
    exit 2
fi
root=$(cd "$(dirname "$0")/.." && pwd)
prepared=$(realpath "$1")
kernel=$(realpath "$2")
kernel_out=$(realpath "$3")
clang_bin=$(realpath "$4")
symvers=$(realpath "$5")
jobs=$7
[[ $jobs =~ ^[1-9][0-9]*$ ]]
python3 "$root/tools/verify_qcacld3_sources.py" "$prepared"
mkdir "$6"
out=$(realpath "$6")
mkdir "$out/source"
tar -C "$prepared" --exclude='./.git' -cf - . | tar -C "$out/source" -xf -
patch --batch --fuzz=0 -p1 -d "$out/source" < "$root/references/nx809j-qcacld3/vendor-config-limit.patch"
case "${NX_QCACLD_SEPARATE_LIM:-0}" in
    0) ;;
    1) patch --batch --fuzz=0 -p1 -d "$out/source" < "$root/references/nx809j-qcacld3/separate-lim.patch" ;;
    *) echo "NX_QCACLD_SEPARATE_LIM must be 0 or 1" >&2; exit 2 ;;
esac
case "${NX_QCACLD_SEPARATE_SME:-0}" in
    0) ;;
    1) patch --batch --fuzz=0 -p1 -d "$out/source" < "$root/references/nx809j-qcacld3/separate-sme.patch" ;;
    *) echo "NX_QCACLD_SEPARATE_SME must be 0 or 1" >&2; exit 2 ;;
esac
cp -a "$kernel_out" "$out/kernel-out"
bash "$root/tools/compile_qcacld_vendor_limit.sh" "$out/source" "$kernel" \
    "$out/kernel-out" "$clang_bin" "$symvers" "$jobs" > "$out/build.log" 2>&1
candidate="$out/source/vendor/qcom/opensource/wlan/qcacld-3.0/qca_cld3_peach_v2.ko"
test -f "$candidate"
echo "Offline candidate $candidate"
