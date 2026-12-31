#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Compile an already prepared isolated QCACLD source tree.
set -euo pipefail
if [[ $# != 6 ]]; then
    echo "Usage: $0 SOURCE KERNEL_SOURCE KERNEL_OUT CLANG_BIN SYMVERS JOBS" >&2
    exit 2
fi
S=$(realpath "$1")
kernel=$(realpath "$2")
kernel_out=$(realpath "$3")
clang_bin=$(realpath "$4")
symvers=$(realpath "$5")
jobs=$6
[[ $jobs =~ ^[1-9][0-9]*$ ]]
export PATH="$clang_bin:$PATH"
extra=()
for setting in MAX_CLIENTS RELEASE; do
    marker="$S/.nx-qcacld3-${setting,,}"
    variable="NX_QCACLD_$setting"
    if [[ -f $marker ]]; then
        saved=$(cat "$marker")
        if [[ -n ${!variable:-} && ${!variable} != "$saved" ]]; then
            echo "Conflicting saved profile for $variable" >&2
            exit 2
        fi
        printf -v "$variable" '%s' "$saved"
    fi
done
if [[ -n "${NX_QCACLD_RELEASE:-}" ]]; then
    [[ $NX_QCACLD_RELEASE =~ ^6\.12\.23[-a-zA-Z0-9._+]*$ ]] || { echo "Invalid kernel release" >&2; exit 2; }
    extra+=("KERNELRELEASE=$NX_QCACLD_RELEASE")
fi
if [[ -n "${NX_QCACLD_MAX_CLIENTS:-}" ]]; then
    [[ $NX_QCACLD_MAX_CLIENTS =~ ^[1-9][0-9]*$ ]] || { echo "Invalid client count" >&2; exit 2; }
    extra+=("CONFIG_MAX_CLIENTS_ALLOWED=$NX_QCACLD_MAX_CLIENTS")
fi
stock_profile=${NX_QCACLD_STOCK_PROFILE_LAYOUT:-}
if [[ -f "$S/.nx-qcacld3-stock-profile-layout" ]]; then
    saved=$(cat "$S/.nx-qcacld3-stock-profile-layout")
    [[ $saved == 1 && ( -z $stock_profile || $stock_profile == 1 ) ]] || {
        echo "Conflicting stock profile layout" >&2; exit 2;
    }
    stock_profile=1
fi
case "$stock_profile" in
    ""|0) ;;
    1) extra+=("CONFIG_CFG_PMO_WOW_FILTERS_MAX=32" "CONFIG_DBR_HOLD_LARGE_MEM=n") ;;
    *) echo "NX_QCACLD_STOCK_PROFILE_LAYOUT must be 0 or 1" >&2; exit 2 ;;
esac
W="$S/vendor/qcom/opensource/wlan"
INC="$S/.nx-qcacld3-include"
test -f "$INC/qmi-overlay/linux/soc/qcom/qmi.h"
# These headers live in the shared source tree. The stock build recorded them
# through qcacld-3.0/cmn, so preserve that diagnostic path in __FILE__.
header_maps=""
for header in dp/wifi3.0/dp_internal.h hal/wifi3.0/hal_generic_api.h \
              umac/cmn_services/obj_mgr/inc/wlan_objmgr_pdev_obj.h; do
    source_header="$W/qca-wifi-host-cmn/$header"
    test -f "$source_header"
    header_maps+=" -fmacro-prefix-map=$source_header=/proc/self/cwd/vendor/qcom/opensource/wlan/qcacld-3.0/cmn/$header"
done
make -j"$jobs" -C "$kernel" O="$kernel_out" ARCH=arm64 LLVM=1 \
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
    KCFLAGS="-fmacro-prefix-map=$S=.. $header_maps -DCONFIG_IPA3=1 -DCONFIG_ARM_SMMU=1 -DCONFIG_QCOM_IOMMU_UTIL=1 -D__ANDROID_COMMON_KERNEL__ -DCONFIG_QCOM_RPROC_COMMON=1 -DCONFIG_QCOM_MINIDUMP=1 -DCONFIG_QCOM_VA_MINIDUMP=1 -DCONFIG_SCHED_WALT=1 -DWALT_GET_CPU_TAKEN_SUPPORT -DIPA_OPT_WIFI_DP_CTRL -DIPA_WDI3_PENDING_BUFF_REPORT -DTX_NSS_STATS_SUPPORT -DWLAN_BCN_RATECODE_ENABLE -DQCA_WIFI_PEACH_V2 -DCONFIG_NL80211_TESTMODE=1 -DWLAN_OPEN_SOURCE -DENABLE_CE4_COMP_DISABLE_HTT_HTC_MISC_LIST -DWLAN_TRACE_HIDE_MAC_ADDRESS -I$INC" \
    KBUILD_EXTRA_SYMBOLS="$symvers" "${extra[@]}" modules
