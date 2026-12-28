#!/usr/bin/env bash
# Build and compare local Qualcomm GLINK candidates.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${DRIVER:?Set DRIVER to altmode-glink or qti_battery_debug}"
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set SYMVERS}"
: "${STOCK:?Set STOCK}"
: "${GLINK_PROVIDER:?Set GLINK_PROVIDER to qti_pmic_glink.ko}"
: "${OUT:?Set OUT to a new directory}"
: "${TEST_PYTHON:=python3}"
flags=(-DCONFIG_QTI_PMIC_GLINK=1)
symargs=()
verifyargs=()
case "$DRIVER" in
 altmode-glink)
  flags+=(-DCONFIG_IPC_LOGGING=1 -DCONFIG_QTI_ALTMODE_GLINK=1)
  symargs+=(--observed-logging-evidence "$ROOT/validation/qcom-ipc-logging-live-ownership.json")
  verifyargs+=(--logging --logging-evidence "$ROOT/validation/qcom-ipc-logging-live-ownership.json")
  ;;
 qti_battery_debug) ;;
 *) echo "Unsupported driver" >&2; exit 2 ;;
esac
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/${DRIVER//-/_}" "$OUT/module"
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" \
 --exclude "$STOCK" --provider "qti_pmic_glink=$GLINK_PROVIDER" "${symargs[@]}"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/soc/qcom -fdebug-prefix-map=$OUT/module=../soc-repo/drivers/soc/qcom -I$OUT/module/include ${flags[*]}" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/$DRIVER.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/verify_qcom_glink_abi.py" --stock "$STOCK" --candidate "$CANDIDATE" \
 --provider "$GLINK_PROVIDER" "${verifyargs[@]}" > "$OUT/abi.json"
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
assert deps(sys.argv[2]) == deps(sys.argv[3])
PY
"$TEST_PYTHON" "$ROOT/tools/test_qcom_glink_candidates.py" --driver "$DRIVER" | tee "$OUT/host-test.txt"
if [[ "$DRIVER" == altmode-glink ]]; then
 "$TEST_PYTHON" "$ROOT/tools/compare_module_metadata.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/metadata.json"
 "$TEST_PYTHON" "$ROOT/tools/test_altmode_glink_arm64.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/arm64.json"
 "$TEST_PYTHON" - "$OUT" <<'PY'
import json
from pathlib import Path
import sys
out = Path(sys.argv[1])
assert all(row["match"] for row in json.loads((out / "metadata.json").read_text())["metadata"].values())
assert json.loads((out / "arm64.json").read_text())["mismatches"] == 0
PY
fi
echo "Offline comparisons passed."
