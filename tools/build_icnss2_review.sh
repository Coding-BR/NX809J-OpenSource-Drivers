#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Offline build and comparison. Never load the output.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${PROVIDER_DIR:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
echo "de9ac427d8057863e054b3c543c204cee9b3d7015e21e5b42510104b4bd8d124  $STOCK" | sha256sum --check --status
"$TEST_PYTHON" "$ROOT/tools/verify_icnss2_sources.py"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
"$TEST_PYTHON" "$ROOT/tools/verify_icnss2_providers.py" --stock "$STOCK" \
    --provider-dir "$PROVIDER_DIR" --symvers "$SYMVERS" > "$OUT/providers.json"
cp -r "$ROOT/drivers/icnss2" "$OUT/module"
providers=()
for name in qcom_ramdump pdr_interface cnss_prealloc rproc_qcom_common wlan_firmware_service qmi_helpers; do
    providers+=(--provider "$name=$PROVIDER_DIR/$name.ko")
done
inferred=(
    --inferred ipc_log_string=qcom_ipc_logging
    --inferred ipc_log_context_create=qcom_ipc_logging
    --inferred ipc_log_context_destroy=qcom_ipc_logging
    --inferred socinfo_get_serial_number=socinfo
    --inferred msm_gpio_mpm_wake_set=pinctrl-msm
    --inferred qmp_get=qcom_aoss
    --inferred qmp_put=qcom_aoss
    --inferred qmp_send=qcom_aoss
)
"$TEST_PYTHON" "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" \
    --output "$OUT/providers.symvers" --exclude "$STOCK" "${providers[@]}" "${inferred[@]}"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
    M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../vendor/qcom/opensource/wlan/platform/icnss2 -fdebug-prefix-map=$OUT/module=../vendor/qcom/opensource/wlan/platform/icnss2" \
    KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
candidate="$OUT/module/icnss2.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" --candidate "$candidate" > "$OUT/versions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_icnss2_review.py" --stock "$STOCK" --candidate "$candidate" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$candidate" > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/test_icnss2_offline.py" --stock "$STOCK" --candidate "$candidate" > "$OUT/emulation.json"
