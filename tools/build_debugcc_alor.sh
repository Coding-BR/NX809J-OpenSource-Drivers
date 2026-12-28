#!/usr/bin/env bash
# Build and compare debugcc-alor locally. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
echo "84accb3b3385091913a2ba151d5bc09bec0ea4ef1b9286d62a167317656d1198  $STOCK" | sha256sum --check --status
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/debugcc-alor" "$OUT/module"
args=(--input "$SYMVERS" --output "$OUT/providers.symvers" --exclude "$STOCK")
args+=(--inferred map_debug_bases=clk-qcom --inferred devm_clk_register_debug_mux=clk-qcom
 --inferred clk_debug_measure_register=clk-qcom --inferred clk_debug_mux_ops=clk-qcom
 --inferred clk_dummy_ops=clk-dummy)
"$TEST_PYTHON" "$ROOT/tools/prepare_module_symvers.py" "${args[@]}"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/clk/qcom -fdebug-prefix-map=$OUT/module=../soc-repo/drivers/clk/qcom -I$OUT/module/include -I$OUT/module -I$KERNEL_SOURCE -DCONFIG_IPC_LOGGING=1" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/debugcc-alor.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/test_debugcc_alor.py" | tee "$OUT/host-test.txt"

"$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/versions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_metadata.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/metadata.json"
"$TEST_PYTHON" "$ROOT/tools/test_debugcc_alor_arm64.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/arm64.json"
"$TEST_PYTHON" - "$OUT" <<'PYTEST'
import json
from pathlib import Path
import sys
out = Path(sys.argv[1])
versions = json.loads((out / "versions.json").read_text())
for kind in ("imports", "exports"):
    row = versions[kind]
    assert not row["stock_only"] and not row["candidate_only"] and not row["crc_differences"], kind
metadata = json.loads((out / "metadata.json").read_text())
assert all(row["match"] for row in metadata["metadata"].values()), "module metadata"
assert json.loads((out / "runtime.json").read_text())["object_normalized_match"]
assert json.loads((out / "arm64.json").read_text())["match"]
PYTEST
