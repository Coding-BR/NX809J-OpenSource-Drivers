#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Build in a fresh private cache. Existing provider builds are only read.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK_DIR:?}" "${PROVIDER_CACHE:?}" "${NEW_OUTPUT:?}" "${NX809J_PROVIDER_CACHE_SESSION:?}"
: "${TEST_PYTHON:=python3}"
OLD_CACHE=$(realpath "$PROVIDER_CACHE")
mkdir "$NEW_OUTPUT"
OUT=$(realpath "$NEW_OUTPUT")
CACHE="$OUT/cache"
mkdir "$CACHE"
for entry in "$OLD_CACHE"/*; do
  name=$(basename "$entry")
  case "$name" in rproc_qcom_common|pdr_interface|qti_pmic_glink) continue ;; esac
  ln -s "$entry" "$CACHE/$name"
done
build_module() {
  local module=$1 reference=$2 output=$3
  "$TEST_PYTHON" "$ROOT/tools/build_source_diagnostic.py" \
    --kernel-source "$KERNEL_SOURCE" --kernel-out "$KERNEL_OUT" \
    --stock "$STOCK_DIR/$module.ko" --test-python "$TEST_PYTHON" \
    --output "$output" --module "$module" --reference "$reference" \
    --provider-directory "$STOCK_DIR" --provider-cache "$CACHE" --prepared-kernel \
    > "$output.log" 2>&1
}
build_module rproc_qcom_common nx809j-rproc-qcom-common-ssr-source-review "$CACHE/rproc_qcom_common"
build_module rproc_qcom_common nx809j-rproc-qcom-common-ssr-source-review "$OUT/rproc-second"
cmp "$CACHE/rproc_qcom_common/module/rproc_qcom_common.ko" "$OUT/rproc-second/module/rproc_qcom_common.ko"
build_module pdr_interface nx809j-pdr-interface-ssr-source-review "$CACHE/pdr_interface"
build_module pdr_interface nx809j-pdr-interface-ssr-source-review "$OUT/pdr-second"
cmp "$CACHE/pdr_interface/module/pdr_interface.ko" "$OUT/pdr-second/module/pdr_interface.ko"
build_module qti_pmic_glink nx809j-qti-pmic-glink-ssr-source-review "$CACHE/qti_pmic_glink"
build_module qti_pmic_glink nx809j-qti-pmic-glink-ssr-source-review "$OUT/pmic-second"
cmp "$CACHE/qti_pmic_glink/module/qti_pmic_glink.ko" "$OUT/pmic-second/module/qti_pmic_glink.ko"
"$TEST_PYTHON" "$ROOT/tools/test_rproc_ssr_emulation.py" --stock "$STOCK_DIR/rproc_qcom_common.ko" \
  --candidate "$CACHE/rproc_qcom_common/module/rproc_qcom_common.ko" > "$OUT/ssr-emulation.json"
