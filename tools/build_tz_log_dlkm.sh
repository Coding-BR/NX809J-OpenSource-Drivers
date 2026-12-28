#!/usr/bin/env bash
# Build and compare the TZ log module locally. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set SYMVERS}"
: "${STOCK:?Set STOCK to the original tz_log_dlkm.ko}"
: "${TMECOM_PROVIDER:?Set TMECOM_PROVIDER to the original tmecom-intf_dlkm.ko}"
: "${OUT:?Set OUT to a new output directory}"
: "${TEST_PYTHON:=python3}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/tz_log_dlkm" "$OUT/module"
inferred=()
for symbol in qcom_scm_get_tz_log_feat_id qcom_scm_get_tz_feat_id_version \
 qcom_scm_register_qsee_log_buf qcom_scm_query_encrypted_log_feature \
 qcom_scm_request_encrypted_log qcom_scm_query_log_status qcom_scm_query_tz_time; do
 inferred+=(--inferred "$symbol=qcom-scm")
done
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" \
 --exclude "$STOCK" --provider "tmecom-intf_dlkm=$TMECOM_PROVIDER" "${inferred[@]}"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../vendor/qcom/opensource/securemsm-kernel/tz_log -DCONFIG_MSM_TMECOM_QMP=1 -DCONFIG_TZLOG_TIME_CONSOLIDATE=1" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/tz_log_dlkm.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
for which in stock candidate; do
 path="$STOCK"; [[ $which != candidate ]] || path="$CANDIDATE"
 modprobe --show-modversions "$path" | sort > "$OUT/$which-versions.txt"
 modinfo -F depends "$path" > "$OUT/$which-depends.txt"
done
diff -u "$OUT/"{stock,candidate}-versions.txt
diff -u "$OUT/"{stock,candidate}-depends.txt
"$TEST_PYTHON" - "$OUT" <<'PY'
import json,sys
from pathlib import Path
p=Path(sys.argv[1])
assert json.loads((p/"runtime.json").read_text())["object_normalized_match"]
f=json.loads((p/"functions.json").read_text())
assert f and all(v["stock"] and v["candidate"] and v["stock"]["raw_sha256"]==v["candidate"]["raw_sha256"] for v in f.values())
PY
python3 "$ROOT/tools/test_tz_log_dlkm.py" | tee "$OUT/host-test.txt"
echo "Offline comparisons passed."
