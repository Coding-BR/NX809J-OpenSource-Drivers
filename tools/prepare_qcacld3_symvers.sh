#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# PROVIDER_DIR contains original .ko files named as below.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${BASE_SYMVERS:?}" "${STOCK:?}" "${PROVIDER_DIR:?}" "${OUT:?}"
args=()
for name in cfg80211 cnss_prealloc qcom_iommu_util ipam sched-walt qcom_va_minidump cnss_nl cnss_utils cnss2 rproc_qcom_common qmi_helpers; do
    args+=(--provider "$name=$PROVIDER_DIR/$name.ko")
done
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$BASE_SYMVERS" \
    --output "$OUT" --exclude "$STOCK" "${args[@]}"
