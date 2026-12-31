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
# Generate the compatibility headers only in the isolated build copy.
inc="$out/source/.nx-qcacld3-include"
mkdir -p "$inc/linux/sched" "$inc/soc/qcom" "$inc/qmi-overlay/linux/soc/qcom"
cp "$root/drivers/cnss2/include/linux/qcom-iommu-util.h" "$inc/linux/qcom-iommu-util.h"
cp "$root/drivers/cnss2/include/soc/qcom/secure_buffer.h" "$inc/soc/qcom/secure_buffer.h"
cp "$root/drivers/cnss2/include/soc/qcom/minidump.h" "$inc/soc/qcom/minidump.h"
cp "$root/references/oneplus-sm8850-qcacld3/headers/walt.h" "$inc/linux/sched/walt.h"
cp "$root/references/nx809j-qmi-provider/qmi.h" "$inc/qmi-overlay/linux/soc/qcom/qmi.h"
patch --batch --fuzz=0 -p1 -d "$out/source" < "$root/references/nx809j-qcacld3/vendor-config-limit.patch"
case "${NX_QCACLD_CHANNEL_WIDTH_LIMIT:-0}" in
    0) ;;
    1) patch --batch --fuzz=0 -p1 -d "$out/source" < "$root/references/nx809j-qcacld3/channel-width-config-limit.patch" ;;
    *) echo "NX_QCACLD_CHANNEL_WIDTH_LIMIT must be 0 or 1" >&2; exit 2 ;;
esac
case "${NX_QCACLD_CONFIG132:-0}" in
    0) ;;
    1) [[ "${NX_QCACLD_CHANNEL_WIDTH_LIMIT:-0}" == 1 ]] || { echo "CONFIG132 requires CHANNEL_WIDTH_LIMIT" >&2; exit 2; }
       patch --batch --fuzz=0 -p1 -d "$out/source" < "$root/references/nx809j-qcacld3/config-policy-132.patch" ;;
    *) echo "NX_QCACLD_CONFIG132 must be 0 or 1" >&2; exit 2 ;;
esac
case "${NX_QCACLD_CONFIG_ENUM132:-0}" in
    0) ;;
    1) [[ "${NX_QCACLD_CONFIG132:-0}" == 1 ]] || { echo "CONFIG_ENUM132 requires CONFIG132" >&2; exit 2; }
       patch --batch --fuzz=0 -p1 -d "$out/source" < "$root/references/nx809j-qcacld3/config-enum-132.patch" ;;
    *) echo "NX_QCACLD_CONFIG_ENUM132 must be 0 or 1" >&2; exit 2 ;;
esac
case "${NX_QCACLD_STOCK_DEFAULTS:-0}" in
    0) ;;
    1) patch --batch --fuzz=0 -p1 -d "$out/source" < "$root/references/nx809j-qcacld3/stock-config-defaults.patch" ;;
    *) echo "NX_QCACLD_STOCK_DEFAULTS must be 0 or 1" >&2; exit 2 ;;
esac
case "${NX_QCACLD_MICODE_DP_LAYOUT:-0}" in
    0) ;;
    1) patch --batch --fuzz=0 -p1 -d "$out/source" < "$root/references/nx809j-qcacld3/micode-dp-layout-experimental.patch" ;;
    *) echo "NX_QCACLD_MICODE_DP_LAYOUT must be 0 or 1" >&2; exit 2 ;;
esac
case "${NX_QCACLD_PREALLOC_RETRY:-0}" in
    0) ;;
    1) patch --batch --fuzz=0 -p1 -d "$out/source" < "$root/references/nx809j-qcacld3/prealloc-retry.patch" ;;
    *) echo "NX_QCACLD_PREALLOC_RETRY must be 0 or 1" >&2; exit 2 ;;
esac
case "${NX_QCACLD_LAPB_GUARD:-0}" in
    0) ;;
    1) patch --batch --fuzz=0 -p1 -d "$out/source" < "$root/references/nx809j-qcacld3/lapb-feature-guard.patch" ;;
    *) echo "NX_QCACLD_LAPB_GUARD must be 0 or 1" >&2; exit 2 ;;
esac
case "${NX_QCACLD_COUNTRY_OPM:-0}" in
    0) ;;
    1) patch --batch --fuzz=0 -p1 -d "$out/source" < "$root/references/nx809j-qcacld3/country-opm-experimental.patch" ;;
    *) echo "NX_QCACLD_COUNTRY_OPM must be 0 or 1" >&2; exit 2 ;;
esac
case "${NX_QCACLD_EHT_SECURITY_ZTE:-0}" in
    0) ;;
    1) patch --batch --fuzz=0 -p1 -d "$out/source" < "$root/references/nx809j-qcacld3/eht-security-zte-experimental.patch" ;;
    *) echo "NX_QCACLD_EHT_SECURITY_ZTE must be 0 or 1" >&2; exit 2 ;;
esac
case "${NX_QCACLD_CHAIN_MASK_ZTE:-0}" in
    0) ;;
    1) [[ ${NX_QCACLD_EHT_SECURITY_ZTE:-0} == 1 ]] || {
           echo "CHAIN_MASK_ZTE requires EHT_SECURITY_ZTE" >&2; exit 2;
       }
       patch --batch --fuzz=0 -p1 -d "$out/source" < "$root/references/nx809j-qcacld3/chain-mask-zte-experimental.patch" ;;
    *) echo "NX_QCACLD_CHAIN_MASK_ZTE must be 0 or 1" >&2; exit 2 ;;
esac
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
if [[ -n "${NX_QCACLD_MAX_CLIENTS:-}" ]]; then
    printf '%s\n' "$NX_QCACLD_MAX_CLIENTS" > "$out/source/.nx-qcacld3-max_clients"
fi
case "${NX_QCACLD_STOCK_PROFILE_LAYOUT:-0}" in
    0) ;;
    1) printf '1\n' > "$out/source/.nx-qcacld3-stock-profile-layout" ;;
    *) echo "NX_QCACLD_STOCK_PROFILE_LAYOUT must be 0 or 1" >&2; exit 2 ;;
esac
if [[ -n "${NX_QCACLD_STOCK_MODULE:-}" ]]; then
    NX_QCACLD_RELEASE=$(python3 "$root/tools/configure_qcacld3_release.py" \
        --stock "$NX_QCACLD_STOCK_MODULE" --kernel-out "$out/kernel-out")
    export NX_QCACLD_RELEASE
    printf '%s\n' "$NX_QCACLD_RELEASE" > "$out/source/.nx-qcacld3-release"
fi
bash "$root/tools/compile_qcacld_vendor_limit.sh" "$out/source" "$kernel" \
    "$out/kernel-out" "$clang_bin" "$symvers" "$jobs" > "$out/build.log" 2>&1
candidate="$out/source/vendor/qcom/opensource/wlan/qcacld-3.0/qca_cld3_peach_v2.ko"
test -f "$candidate"
echo "Offline candidate $candidate"
