#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Full diagnostic IPA module. Imported CRCs are taken from the stock module.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
if [[ $# != 7 ]]; then
    echo "Usage: $0 IPA_CHECKOUT PROJECT_SOURCE KERNEL_SOURCE KERNEL_OUT CLANG_BIN STOCK_DIR NEW_OUT" >&2
    exit 2
fi
checkout=$(realpath "$1"); project=$(realpath "$2"); kernel=$(realpath "$3")
kernel_out=$(realpath "$4"); clang_bin=$(realpath "$5"); stock=$(realpath "$6")
mkdir "$7"; out=$(realpath "$7")
export PATH="$clang_bin:$PATH"
python=${TEST_PYTHON:-python3}
manifest="$root/references/oneplus-sm8850-dataipa-c368/manifest.json"
"$python" "$root/tools/verify_qcacld3_ipa_sources.py" "$checkout/vendor/qcom/opensource/dataipa" "$manifest"
echo '51f90b0a374c278843ef371cac935aedc217d6f706be4bcb031eaf2dc50e3829  '"$checkout/.nx-overlay-full/uapi/linux/msm_rmnet.h" | sha256sum -c -
cp -a --reflink=auto "$checkout/vendor/qcom/opensource/dataipa" "$out/source"
cp -a --reflink=auto "$kernel_out" "$out/kernel-out"
qmi="$root/references/oneplus-sm8850-icnss2/include/linux/soc/qcom/qmi.h"
echo '04da25600622dd5a760cf130eb04a1361e18ada2c0de65ed98a288e5bc367033  '"$qmi" | sha256sum -c -
mkdir -p "$out/include/linux/soc/qcom"
cp "$qmi" "$out/include/linux/soc/qcom/qmi.h"
"$python" "$root/tools/prepare_qcacld3_ipa_diagnostic_symvers.py" --stock-dir "$stock" --output "$out/diagnostic.symvers"
d="$out/source"; t="$d/drivers/platform/msm"
make -j"${JOBS:-6}" -C "$kernel" O="$out/kernel-out" ARCH=arm64 LLVM=1 \
    KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= \
    CONFIG_DEBUG_INFO_BTF_MODULES= M="$t/ipa" CONFIG_IPA3=m CONFIG_IPA_CLIENTS_MANAGER=y \
    CONFIG_RMNET_IPA3=y CONFIG_RNDIS_IPA=y CONFIG_IPA3_REGDUMP=y CONFIG_IPA3_REGDUMP_IPA_5_5=y \
    "NOSTDINC_FLAGS=-nostdinc -I$out/include -I$project/drivers/q6v5-pas-reconstructed/include" \
    KBUILD_EXTRA_SYMBOLS="$out/diagnostic.symvers" \
    KCFLAGS="-Wno-error=visibility -Wno-error=shift-count-overflow -DCONFIG_IPC_LOGGING=1 -DCONFIG_QCOM_MDT_LOADER=1 -DCONFIG_QCOM_VA_MINIDUMP=1 -DCONFIG_QCOM_RAMDUMP=1 -DCONFIG_QCOM_RPROC_COMMON=1 -DCONFIG_QCOM_Q6V5_PAS=1 -DCONFIG_USB_F_GSI=1 -fmacro-prefix-map=$d=../vendor/qcom/opensource/dataipa -include $d/config/dataipa_vendor.h -DCONFIG_IPA_CLIENTS_MANAGER=1 -I$project/drivers/cnss2/include -I$project/drivers/usb-f-gsi/include -I$project/drivers/rmnet_mem -I$checkout/.nx-overlay-full -I$t/include -I$t/include/linux -I$t/include/uapi -I$t/gsi -I$t/gsi/gsihal -I$t/ipa -I$t/ipa/ipa_v3 -I$t/ipa/ipa_v3/ipahal -I$t/ipa/ipa_clients -I$t/ipa/ipa_v3/dump -I$t/ipa/ipa_v3/dump/ipa5.5" \
    ipam.ko > "$out/build.log" 2>&1
"$python" "$root/tools/audit_qcacld3_ipa_full.py" --stock "$stock/ipam.ko" \
    --candidate "$t/ipa/ipam.ko" --scope "$root/validation/qcacld3-ipa-object-audit.json" --output "$out/audit.json"
echo "Offline diagnostic module: $out"
