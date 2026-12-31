#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Build cfg80211 with the observed source paths and default power-save policy.
set -euo pipefail
if [[ $# != 5 ]]; then
    echo "Usage: $0 KERNEL_SOURCE KERNEL_OUT CLANG_BIN STOCK_DIR NEW_OUTPUT" >&2
    exit 2
fi
root=$(cd "$(dirname "$0")/.." && pwd)
kernel=$(realpath "$1")
kernel_out=$(realpath "$2")
clang_bin=$(realpath "$3")
stock=$(realpath "$4")
mkdir "$5"
out=$(realpath "$5")
export PATH="$clang_bin:$PATH"
cp -a --reflink=auto "$kernel_out" "$out/kernel-out"
cp -a "$kernel/net/wireless" "$out/wireless"
"$kernel/scripts/config" --file "$out/kernel-out/.config" \
    -e WLAN -m CFG80211 -m MAC80211 -e NL80211_TESTMODE -d CFG80211_CRDA_SUPPORT \
    -d CFG80211_DEFAULT_PS -e DEBUG_INFO_BTF -e DEBUG_INFO_BTF_MODULES -e MODULE_ALLOW_BTF_MISMATCH \
    -e SCHED_CLASS_EXT -e EXT_GROUP_SCHED --set-str MODULE_SIG_PROTECT_LIST ""
make -C "$kernel" O="$out/kernel-out" ARCH=arm64 LLVM=1 \
    olddefconfig prepare0 > "$out/prepare.log" 2>&1
grep -qx 'CONFIG_CFG80211=m' "$out/kernel-out/.config"
grep -qx 'CONFIG_DEBUG_INFO_BTF_MODULES=y' "$out/kernel-out/.config"
python3 "$root/tools/imem_diagnostic_symvers.py" "$stock" "$out/base.symvers"
args=()
while read -r crc name; do args+=(--inferred "$name=rfkill"); done < <(
    modprobe --show-modversions "$stock/cfg80211.ko" | grep -E '[[:space:]]rfkill_')
python3 "$root/tools/prepare_module_symvers.py" --input "$out/base.symvers" \
    --output "$out/cfg-providers.symvers" --exclude "$stock/cfg80211.ko" "${args[@]}"
make -j"${JOBS:-6}" -C "$kernel" O="$out/kernel-out" ARCH=arm64 LLVM=1 \
    KBUILD_GENDWARFKSYMS_STABLE=1 M="$out/wireless" \
    KBUILD_EXTRA_SYMBOLS="$out/cfg-providers.symvers" \
    KCFLAGS="-fmacro-prefix-map=$out/wireless=../soc-repo/net/wireless" \
    modules > "$out/build.log" 2>&1
echo "Offline cfg80211 candidate $out/wireless/cfg80211.ko"
