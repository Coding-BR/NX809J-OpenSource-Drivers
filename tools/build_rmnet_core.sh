#!/usr/bin/env bash
# Build and compare locally. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${PROVIDERS:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
"$TEST_PYTHON" "$ROOT/tools/verify_rmnet_core_sources.py"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/rmnet_core" "$OUT/module"
cp -a "$ROOT/drivers/pdr_interface/include" "$OUT/qmi-include"
args=()
for name in ipam rmnet_mem rmnet_ctl qmi_helpers; do
  args+=(--provider "$name=$PROVIDERS/$name.ko")
done
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" \
 --exclude "$STOCK" "${args[@]}"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../vendor/qcom/opensource/datarmnet/core -DRMNET_TRACE_INCLUDE_PATH=. -DCONFIG_IPA3=1 -DCONFIG_RMNET_LA_PLATFORM=1 -I$OUT/module -I$OUT/module/include -I$OUT/module/include/uapi -I$ROOT/drivers/rmnet_mem -I$ROOT/drivers/rmnet_mem/include/uapi/linux -include $OUT/qmi-include/linux/soc/qcom/qmi.h" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/rmnet_core.ko"
"$TEST_PYTHON" "$ROOT/tools/map_codetag_symbols.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/symbol-map.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" \
 --codetag-lines --named-bss --symbol-map "$OUT/symbol-map.json" > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/all-functions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_bug_entries.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/bugs.json"
"$TEST_PYTHON" "$ROOT/tools/test_rmnet_core.py" | tee "$OUT/host-test.txt"
