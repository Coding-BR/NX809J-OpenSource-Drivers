#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Rebuild the twelve scoped CNSS2 module providers from pinned project sources.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK_DIR:?}" "${OUT:?}" "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT must be new" >&2; exit 1; }
mkdir "$OUT"
OUT=$(realpath "$OUT")
mkdir "$OUT/builds" "$OUT/cache"
export NX809J_PROVIDER_CACHE_SESSION="cnss2-$(date +%s)-$$"
for entry in qmi_helpers:qmi-helpers cnss_prealloc:cnss-prealloc cnss_utils:cnss-utils \
 cnss_plat_ipc_qmi_svc:cnss-plat-ipc-qmi-svc cmd-db:cmd-db qcom_ramdump:qcom-ramdump \
 smem:smem qcom_aoss:qcom-aoss memory_dump_v2:memory-dump-v2 minidump:minidump \
 pinctrl-msm:pinctrl-msm wlan_firmware_service:wlan-firmware-service; do
    name=${entry%%:*}
    ref=${entry#*:}
    "$TEST_PYTHON" "$root/tools/build_source_diagnostic.py" --module "$name" \
      --reference "nx809j-$ref-source-abi" --kernel-source "$KERNEL_SOURCE" \
      --kernel-out "$KERNEL_OUT" --stock "$STOCK_DIR/$name.ko" --test-python "$TEST_PYTHON" \
      --output "$OUT/builds/$name" --provider-directory "$STOCK_DIR" \
      --provider-cache "$OUT/cache" > "$OUT/$name.log" 2>&1
    echo "$name passed"
done
echo "Provider builds: $OUT/builds"
