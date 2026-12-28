#!/usr/bin/env bash
# Build and compare charger ulog GLINK locally.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set SYMVERS}"
: "${STOCK:?Set STOCK to charger-ulog-glink.ko}"
: "${GLINK_PROVIDER:?Set GLINK_PROVIDER to qti_pmic_glink.ko}"
: "${OUT:?Set OUT to a new directory}"
: "${TEST_PYTHON:=python3}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/charger_ulog_glink" "$OUT/module"
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" \
 --exclude "$STOCK" --provider "qti_pmic_glink=$GLINK_PROVIDER" \
 --inferred ipc_log_context_create=qcom_ipc_logging --inferred ipc_log_context_destroy=qcom_ipc_logging \
 --inferred ipc_log_string=qcom_ipc_logging
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../vendor/drivers/soc/qcom -I$OUT/module/include -DCONFIG_QTI_PMIC_GLINK=1 -DCONFIG_IPC_LOGGING=1" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/charger-ulog-glink.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/verify_charger_ulog_glink_abi.py" --stock "$STOCK" --candidate "$CANDIDATE" \
 --provider "$GLINK_PROVIDER" > "$OUT/abi.json"
"$TEST_PYTHON" - "$OUT" "$STOCK" "$CANDIDATE" <<'PY'
import json, subprocess, sys
from pathlib import Path
p = Path(sys.argv[1])
assert json.loads((p / "runtime.json").read_text())["object_normalized_match"]
f = json.loads((p / "functions.json").read_text())
assert f and all(v["stock"] and v["candidate"] and v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"] for v in f.values())
deps = lambda x: set(filter(None, subprocess.check_output(["modinfo", "-F", "depends", x], text=True).strip().split(",")))
assert deps(sys.argv[2]) == deps(sys.argv[3])
PY
"$TEST_PYTHON" "$ROOT/tools/test_charger_ulog_glink.py" | tee "$OUT/host-test.txt"
echo "Offline comparisons passed. Logging provider ownership requires review."
