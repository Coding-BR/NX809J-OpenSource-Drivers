#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Compile only in the dedicated source checkout. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${SOURCE_DIR:?}" "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${ANDROID_CLANG_BIN:?}"
: "${JOBS:=12}"
: "${QCACLD3_IOMMU_PROFILE:=inferred}"
case "$QCACLD3_IOMMU_PROFILE" in
    inferred) IOMMU_FLAGS='-DCONFIG_ARM_SMMU=1 -DCONFIG_QCOM_IOMMU_UTIL=1' ;;
    kernel) IOMMU_FLAGS='' ;;
    *) echo "Unknown QCACLD3_IOMMU_PROFILE: $QCACLD3_IOMMU_PROFILE" >&2; exit 1 ;;
esac
: "${QCACLD3_QMI_PROFILE:=kernel}"
case "$QCACLD3_QMI_PROFILE" in
    kernel) ;;
    oneplus)
        python3 - "$ROOT" <<'PY'
import hashlib,json,pathlib,sys
root=pathlib.Path(sys.argv[1])
for entry in json.loads((root/"references/nx809j-qmi-provider/sources.json").read_text()):
    path=root/entry["local_path"]
    if hashlib.sha256(path.read_bytes()).hexdigest()!=entry["sha256"]:
        raise SystemExit("QMI source hash mismatch: "+str(path))
PY
        ;;
    *) echo "Unknown QCACLD3_QMI_PROFILE: $QCACLD3_QMI_PROFILE" >&2; exit 1 ;;
esac
CLANG_VERSION=$("$ANDROID_CLANG_BIN/clang" --version | sed -n '1p')
if [[ "$CLANG_VERSION" != *"12833971"* || "$CLANG_VERSION" != *"r536225"* ]]; then
    echo "Expected NX809J kernel Clang build 12833971 (r536225); got: $CLANG_VERSION" >&2
    exit 1
fi
PATH="$ANDROID_CLANG_BIN:$PATH"
export PATH
REV=c36883418ca9ecd2c1e6e4a917ee319e3adaa6be
[ "$(git -C "$SOURCE_DIR" rev-parse HEAD)" = "$REV" ]
PATCH="$ROOT/references/oneplus-sm8850-qcacld3-137c/compatibility.patch"
git -C "$SOURCE_DIR" apply --reverse --check "$PATCH"
python3 "$ROOT/tools/verify_qcacld3_sources.py" "$SOURCE_DIR" --reference "$ROOT/references/oneplus-sm8850-qcacld3-137c"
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
QMI_MAKE_ARGS=()
if [[ "$QCACLD3_QMI_PROFILE" == oneplus ]]; then
    mkdir -p "$INC/qmi-overlay/linux/soc/qcom"
    copy_header_if_changed "$ROOT/references/nx809j-qmi-provider/qmi.h" "$INC/qmi-overlay/linux/soc/qcom/qmi.h"
    QMI_MAKE_ARGS+=("NOSTDINC_FLAGS=-nostdinc -I$INC/qmi-overlay")
fi
make -j"$JOBS" -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
    "${QMI_MAKE_ARGS[@]}" \
    M="$W/qcacld-3.0" WLAN_ROOT="$W/qcacld-3.0" WLAN_COMMON_ROOT=cmn \
    WLAN_COMMON_INC="$W/qca-wifi-host-cmn" WLAN_FW_API="$W/fw-api" \
    WLAN_PLATFORM_INC="$W/platform/inc" DATA_IPA_INC="$S/vendor/qcom/opensource/dataipa/drivers/platform/msm/include" \
    MODNAME=qca_cld3_peach_v2 CHIP_NAME=peach_v2 CONFIG_IPA_OUT_OF_TREE=y \
    CONFIG_FEATURE_MGMT_RX_OVER_SRNG=y CONFIG_IPA_OPT_WIFI_DP_LOGGING=y CONFIG_FEATURE_EPM=y \
    CONFIG_QCA_WIFI_FTM=y QCA_WIFI_FTM_NL80211=y CONFIG_NL80211_TESTMODE=y \
    CONFIG_LINUX_QCMBR=y CONFIG_WLAN_DUMP_IN_PROGRESS=y \
    CONFIG_DRIVER_PASSTHRU_MODE=n \
    CONFIG_WLAN_DISABLE_EXPORT_SYMBOL=y CONFIG_CNSS_HW_SECURE_DISABLE=y CONFIG_WLAN_TX_POWERBOOST=y \
    WLAN_CTRL_NAME=wlan CONFIG_QCA_CLD_WLAN=m \
    CONFIG_QCA_CLD_WLAN_PROFILE=canoe_gki_peach-v2 KCFLAGS="-DCONFIG_IPA3=1 $IOMMU_FLAGS -D__ANDROID_COMMON_KERNEL__ -DCONFIG_QCOM_RPROC_COMMON=1 -DCONFIG_QCOM_MINIDUMP=1 -DCONFIG_QCOM_VA_MINIDUMP=1 -DCONFIG_SCHED_WALT=1 -DWALT_GET_CPU_TAKEN_SUPPORT -DIPA_OPT_WIFI_DP_CTRL -DIPA_WDI3_PENDING_BUFF_REPORT -DTX_NSS_STATS_SUPPORT -DWLAN_BCN_RATECODE_ENABLE -DQCA_WIFI_PEACH_V2 -DCONFIG_NL80211_TESTMODE=1 -DWLAN_OPEN_SOURCE -DENABLE_CE4_COMP_DISABLE_HTT_HTC_MISC_LIST -DWLAN_TRACE_HIDE_MAC_ADDRESS -I$INC" \
    KBUILD_EXTRA_SYMBOLS="$SYMVERS" modules
