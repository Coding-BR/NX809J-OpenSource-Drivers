#!/usr/bin/env bash
# Build and compare the system PM violators module locally.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set SYMVERS}"
: "${STOCK:?Set STOCK to sys_pm_vx.ko}"
: "${STATS_PROVIDER:?Set STATS_PROVIDER to qcom_stats.ko}"
: "${OUT:?Set OUT to a new directory}"
: "${TEST_PYTHON:=python3}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/sys_pm_vx" "$OUT/module"
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" \
 --exclude "$STOCK" --provider "qcom_stats=$STATS_PROVIDER" \
 --inferred qmp_get=qcom_aoss --inferred qmp_put=qcom_aoss --inferred qmp_send=qcom_aoss
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/soc/qcom -DCONFIG_QCOM_STATS=1 -DCONFIG_QCOM_AOSS_QMP=1" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/sys_pm_vx.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/extract_sys_pm_vx_tables.py" "$STOCK" --candidate "$CANDIDATE" > "$OUT/platform-tables.json"
"$TEST_PYTHON" "$ROOT/tools/verify_sys_pm_vx_abi.py" --stock "$STOCK" --candidate "$CANDIDATE" \
 --stats-provider "$STATS_PROVIDER" > "$OUT/abi.json"
"$TEST_PYTHON" - "$OUT" "$STOCK" "$CANDIDATE" <<'PY'
import json,subprocess,sys
from pathlib import Path
p=Path(sys.argv[1])
assert json.loads((p/"runtime.json").read_text())["object_normalized_match"]
f=json.loads((p/"functions.json").read_text())
assert f and all(v["stock"] and v["candidate"] and v["stock"]["raw_sha256"]==v["candidate"]["raw_sha256"] for v in f.values())
deps=lambda x:set(filter(None,subprocess.check_output(["modinfo","-F","depends",x],text=True).strip().split(",")))
assert deps(sys.argv[2])==deps(sys.argv[3])
PY
"$TEST_PYTHON" "$ROOT/tools/test_sys_pm_vx.py" | tee "$OUT/host-test.txt"
echo "Offline comparison passed. AOSS provider remains unverified."
