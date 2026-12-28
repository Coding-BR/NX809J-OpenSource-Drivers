#!/usr/bin/env bash
# Build and compare debugcc-alor locally. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/debugcc-alor" "$OUT/module"
args=(--input "$SYMVERS" --output "$OUT/providers.symvers" --exclude "$STOCK")
args+=(--inferred map_debug_bases=clk-qcom --inferred devm_clk_register_debug_mux=clk-qcom
 --inferred clk_debug_measure_register=clk-qcom --inferred clk_debug_mux_ops=clk-qcom
 --inferred clk_dummy_ops=clk-dummy)
python3 "$ROOT/tools/prepare_module_symvers.py" "${args[@]}"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/clk/qcom -I$OUT/module/include -I$OUT/module -I$KERNEL_SOURCE -DCONFIG_IPC_LOGGING=1" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/debugcc-alor.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/test_debugcc_alor.py" | tee "$OUT/host-test.txt"
