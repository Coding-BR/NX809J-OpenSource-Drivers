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
cp -a "$kernel_out" "$out/kernel-out"
export PATH="$clang_bin:$PATH"
S="$out/source"
W="$S/vendor/qcom/opensource/wlan"
INC="$S/.nx-qcacld3-include"
test -f "$INC/qmi-overlay/linux/soc/qcom/qmi.h"
make -j"$jobs" -C "$kernel" O="$out/kernel-out" ARCH=arm64 LLVM=1 \
    KBUILD_GENDWARFKSYMS_STABLE=1 "NOSTDINC_FLAGS=-nostdinc -I$INC/qmi-overlay" \
    M="$W/qcacld-3.0" WLAN_ROOT="$W/qcacld-3.0" WLAN_COMMON_ROOT=cmn \
    WLAN_COMMON_INC="$W/qca-wifi-host-cmn" WLAN_FW_API="$W/fw-api" \
    WLAN_PLATFORM_INC="$W/platform/inc" DATA_IPA_INC="$S/vendor/qcom/opensource/dataipa/drivers/platform/msm/include" \
    MODNAME=qca_cld3_peach_v2 CHIP_NAME=peach_v2 CONFIG_IPA_OUT_OF_TREE=y \
    CONFIG_FEATURE_MGMT_RX_OVER_SRNG=y CONFIG_IPA_OPT_WIFI_DP_LOGGING=y CONFIG_FEATURE_EPM=y \
    CONFIG_QCA_WIFI_FTM=y QCA_WIFI_FTM_NL80211=y CONFIG_NL80211_TESTMODE=y \
    CONFIG_LINUX_QCMBR=y CONFIG_WLAN_DUMP_IN_PROGRESS=y CONFIG_DRIVER_PASSTHRU_MODE=n \
    CONFIG_WLAN_DISABLE_EXPORT_SYMBOL=y CONFIG_CNSS_HW_SECURE_DISABLE=y CONFIG_WLAN_TX_POWERBOOST=y \
    WLAN_CTRL_NAME=wlan CONFIG_QCA_CLD_WLAN=m CONFIG_QCA_CLD_WLAN_PROFILE=canoe_gki_peach-v2 \
    KCFLAGS="-DCONFIG_IPA3=1 -DCONFIG_ARM_SMMU=1 -DCONFIG_QCOM_IOMMU_UTIL=1 -D__ANDROID_COMMON_KERNEL__ -DCONFIG_QCOM_RPROC_COMMON=1 -DCONFIG_QCOM_MINIDUMP=1 -DCONFIG_QCOM_VA_MINIDUMP=1 -DCONFIG_SCHED_WALT=1 -DWALT_GET_CPU_TAKEN_SUPPORT -DIPA_OPT_WIFI_DP_CTRL -DIPA_WDI3_PENDING_BUFF_REPORT -DTX_NSS_STATS_SUPPORT -DWLAN_BCN_RATECODE_ENABLE -DQCA_WIFI_PEACH_V2 -DCONFIG_NL80211_TESTMODE=1 -DWLAN_OPEN_SOURCE -DENABLE_CE4_COMP_DISABLE_HTT_HTC_MISC_LIST -DWLAN_TRACE_HIDE_MAC_ADDRESS -I$INC" \
    KBUILD_EXTRA_SYMBOLS="$symvers" modules > "$out/build.log" 2>&1
echo "Offline candidate $W/qcacld-3.0/qca_cld3_peach_v2.ko"
