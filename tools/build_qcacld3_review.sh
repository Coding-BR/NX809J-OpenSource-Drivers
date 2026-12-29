#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Compile only in the dedicated source checkout. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${SOURCE_DIR:?}" "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}"
: "${JOBS:=12}"
REV=4c03af1d6d462b9573a7a9f85b983c6bae49497a
[ "$(git -C "$SOURCE_DIR" rev-parse HEAD)" = "$REV" ]
git -C "$SOURCE_DIR" apply --reverse --check "$ROOT/references/oneplus-sm8850-qcacld3/compatibility.patch"
python3 "$ROOT/tools/verify_qcacld3_sources.py" "$SOURCE_DIR"
W=$(cd "$SOURCE_DIR/vendor/qcom/opensource/wlan" && pwd)
S=$(cd "$SOURCE_DIR" && pwd)
INC="$S/.nx-qcacld3-include"
mkdir -p "$INC/linux/sched" "$INC/soc/qcom"
copy_header_if_changed() {
    cmp -s "$1" "$2" || cp "$1" "$2"
}
copy_header_if_changed "$ROOT/drivers/cnss2/include/linux/qcom-iommu-util.h" "$INC/linux/qcom-iommu-util.h"
copy_header_if_changed "$ROOT/drivers/cnss2/include/soc/qcom/secure_buffer.h" "$INC/soc/qcom/secure_buffer.h"
copy_header_if_changed "$ROOT/drivers/cnss2/include/soc/qcom/minidump.h" "$INC/soc/qcom/minidump.h"
copy_header_if_changed "$ROOT/references/oneplus-sm8850-qcacld3/headers/walt.h" "$INC/linux/sched/walt.h"
make -j"$JOBS" -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
    M="$W/qcacld-3.0" WLAN_ROOT="$W/qcacld-3.0" WLAN_COMMON_ROOT=cmn \
    WLAN_COMMON_INC="$W/qca-wifi-host-cmn" WLAN_FW_API="$W/fw-api" \
    WLAN_PLATFORM_INC="$W/platform/inc" DATA_IPA_INC="$S/vendor/qcom/opensource/dataipa/drivers/platform/msm/include" \
    MODNAME=qca_cld3_peach_v2 CONFIG_IPA_OUT_OF_TREE=y CONFIG_DRIVER_PASSTHRU_MODE=n \
    CONFIG_WLAN_DISABLE_EXPORT_SYMBOL=y CONFIG_CNSS_HW_SECURE_DISABLE=y CONFIG_WLAN_TX_POWERBOOST=y \
    WLAN_CTRL_NAME=wlan CONFIG_QCA_CLD_WLAN=m \
    CONFIG_QCA_CLD_WLAN_PROFILE=canoe_gki_peach-v2 KCFLAGS="-DCONFIG_IPA3=1 -DCONFIG_ARM_SMMU=1 -DCONFIG_QCOM_IOMMU_UTIL=1 -D__ANDROID_COMMON_KERNEL__ -DCONFIG_QCOM_RPROC_COMMON=1 -DCONFIG_QCOM_MINIDUMP=1 -DCONFIG_QCOM_VA_MINIDUMP=1 -DCONFIG_SCHED_WALT=1 -DWALT_GET_CPU_TAKEN_SUPPORT -DIPA_OPT_WIFI_DP_CTRL -DIPA_WDI3_PENDING_BUFF_REPORT -I$INC" \
    KBUILD_EXTRA_SYMBOLS="$SYMVERS" modules
