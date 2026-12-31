#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Diagnostic module-mode build of six IPA objects. No device operations.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
if [[ $# != 7 ]]; then
    echo "Usage: $0 IPA_CHECKOUT PROJECT_SOURCE KERNEL_SOURCE KERNEL_OUT CLANG_BIN STOCK_DIR NEW_OUT" >&2
    exit 2
fi
checkout=$(realpath "$1")
project=$(realpath "$2")
kernel=$(realpath "$3")
kernel_out=$(realpath "$4")
clang_bin=$(realpath "$5")
stock=$(realpath "$6")
mkdir "$7"
out=$(realpath "$7")
export PATH="$clang_bin:$PATH"
python=${TEST_PYTHON:-python3}
manifest="$root/references/oneplus-sm8850-dataipa-c368/manifest.json"
"$python" "$root/tools/verify_qcacld3_ipa_sources.py" "$checkout/vendor/qcom/opensource/dataipa" "$manifest"
echo '6620ab4108e39f384a521f04345db43d983c213356ba9dfb538c99670bf68311  '"$checkout/.nx-overlay/uapi/linux/msm_rmnet.h" | sha256sum -c -
cp -a --reflink=auto "$checkout/vendor/qcom/opensource/dataipa" "$out/source"
cp -a --reflink=auto "$kernel_out" "$out/kernel-out"
d="$out/source"
t="$d/drivers/platform/msm"
make -j"${JOBS:-6}" -C "$kernel" O="$out/kernel-out" ARCH=arm64 LLVM=1 \
    KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= \
    CONFIG_DEBUG_INFO_BTF_MODULES= M="$t/ipa" CONFIG_IPA3=m CONFIG_IPA_CLIENTS_MANAGER=y \
    CONFIG_RMNET_IPA3=y CONFIG_RNDIS_IPA=y CONFIG_IPA3_REGDUMP=y CONFIG_IPA3_REGDUMP_IPA_5_5=y \
    "ipam-y=ipa_clients/ipa_wdi3.o ipa_v3/ipa_dp.o ipa_v3/ipa_utils.o ipa_v3/ipa_intf.o ipa_v3/ipa_uc_wdi.o ipa_v3/ipa.o" \
    "NOSTDINC_FLAGS=-nostdinc -I$project/drivers/q6v5-pas-reconstructed/include" \
    KCFLAGS="-Wno-error=visibility -Wno-error=shift-count-overflow -DCONFIG_IPC_LOGGING=1 -DCONFIG_QCOM_MDT_LOADER=1 -fmacro-prefix-map=$d=../vendor/qcom/opensource/dataipa -include $d/config/dataipa_vendor.h -DCONFIG_IPA_CLIENTS_MANAGER=1 -I$project/drivers/cnss2/include -I$project/drivers/usb-f-gsi/include -I$project/drivers/rmnet_mem -I$checkout/.nx-overlay -I$t/include -I$t/include/linux -I$t/include/uapi -I$t/gsi -I$t/gsi/gsihal -I$t/ipa -I$t/ipa/ipa_v3 -I$t/ipa/ipa_v3/ipahal -I$t/ipa/ipa_clients -I$t/ipa/ipa_v3/dump -I$t/ipa/ipa_v3/dump/ipa5.5" \
    ipam.o > "$out/build.log" 2>&1
"$python" "$root/tools/audit_qcacld3_ipa_objects.py" --stock-dir "$stock" --object-root "$t/ipa" \
    --source-root "$d" --manifest "$manifest" --output "$out/audit.json"
echo "Offline partial object audit: $out"
