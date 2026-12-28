#!/usr/bin/env bash
# Build and compare Qualcomm statistics locally.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set SYMVERS}"
: "${STOCK:?Set STOCK}"
: "${OUT:?Set OUT to a new directory}"
: "${TEST_PYTHON:=python3}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/qcom_stats" "$OUT/module"
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" \
 --exclude "$STOCK" --inferred qcom_smem_get=smem --inferred qmp_get=qcom_aoss --inferred qmp_send=qcom_aoss
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/soc/qcom -I$OUT/module/include -I$KERNEL_SOURCE -DCONFIG_QCOM_AOSS_QMP=1 -DCONFIG_QCOM_STATS=1 -DCONFIG_QCOM_SMEM=1" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/qcom_stats.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" - "$OUT" "$STOCK" "$CANDIDATE" <<'PY'
import json, subprocess, sys
from pathlib import Path
p = Path(sys.argv[1])
assert json.loads((p / "runtime.json").read_text())["object_normalized_match"]
functions = json.loads((p / "functions.json").read_text())
assert functions and all(v["stock"] and v["candidate"] and v["stock"]["raw_sha256"] == v["candidate"]["raw_sha256"] for v in functions.values())
def query(flag, path):
    r = subprocess.run(["modprobe", flag, path], capture_output=True, text=True)
    if r.returncode and "No data available" not in r.stderr:
        raise RuntimeError(r.stderr)
    return sorted(r.stdout.splitlines())
assert query("--show-modversions", sys.argv[2]) == query("--show-modversions", sys.argv[3])
assert query("--show-exports", sys.argv[2]) == query("--show-exports", sys.argv[3])
deps = lambda x: set(filter(None, subprocess.check_output(["modinfo", "-F", "depends", x], text=True).strip().split(",")))
assert deps(sys.argv[2]) - deps(sys.argv[3]) == {"clk-qcom"}
assert deps(sys.argv[3]) == {"qcom_aoss", "smem"}
PY
"$TEST_PYTHON" "$ROOT/tools/test_qcom_stats.py" | tee "$OUT/host-test.txt"
echo "Offline comparisons passed with dependency review pending."
