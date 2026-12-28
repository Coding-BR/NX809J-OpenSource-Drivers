#!/usr/bin/env bash
# Build and compare qcom_sysmon locally. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set SYMVERS}"
: "${STOCK:?Set STOCK to qcom_sysmon.ko}"
: "${QMI_PROVIDER:?Set QMI_PROVIDER to qmi_helpers.ko}"
: "${RPROC_PROVIDER:?Set RPROC_PROVIDER to rproc_qcom_common.ko}"
: "${OUT:?Set OUT to a new directory}"
: "${TEST_PYTHON:=python3}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/qcom_sysmon" "$OUT/module"
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" \
 --exclude "$STOCK" --provider "qmi_helpers=$QMI_PROVIDER" --provider "rproc_qcom_common=$RPROC_PROVIDER"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/remoteproc -include $ROOT/drivers/qmi-helpers/qmi-target.h -DCONFIG_QCOM_SYSMON=1 -DCONFIG_RPROC_SYSMON_NOTIF_TIMEOUT=10000 -DCONFIG_RPROC_SYSMON_SHUTDOWN_NOTIF_TIMEOUT=10000" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/qcom_sysmon.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/verify_qcom_sysmon_abi.py" --stock "$STOCK" --candidate "$CANDIDATE" \
 --qmi-provider "$QMI_PROVIDER" --rproc-provider "$RPROC_PROVIDER" > "$OUT/abi.json"
"$TEST_PYTHON" - "$OUT" <<'PY'
import json,sys
from pathlib import Path
p=Path(sys.argv[1])
assert json.loads((p/"runtime.json").read_text())["object_normalized_match"]
f=json.loads((p/"functions.json").read_text())
assert f and all(v["stock"] and v["candidate"] and v["stock"]["raw_sha256"]==v["candidate"]["raw_sha256"] for v in f.values())
PY
"$TEST_PYTHON" "$ROOT/tools/test_qcom_sysmon.py" | tee "$OUT/host-test.txt"
echo "Offline comparisons passed."
