#!/usr/bin/env bash
# Build and compare locally. No device access or module loading.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}" "${KERNEL_OUT:?Set KERNEL_OUT}" \
  "${SYMVERS:?Set SYMVERS}" "${STOCK:?Set STOCK}" "${OUT:?Set OUT to a new directory}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/qti_dynamic_hw_trip/." "$OUT/module/"
"$TEST_PYTHON" "$ROOT/tools/prepare_thermal_providers.py" "$SYMVERS" "$STOCK" "$OUT/providers.symvers"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/thermal/qcom -fdebug-prefix-map=$OUT/module=../soc-repo/drivers/thermal/qcom" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/qti_dynamic_hw_trip.ko"
REF="$ROOT/references/nx809j-qti-dynamic-hw-trip"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" \
 --codetag-lines --named-bss --symbol-map "$REF/symbol-map.json" \
 --anonymous-rodata-map "$REF/anonymous-rodata.json" > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/test_qti_dynamic_hw_trip_emulation.py" --stock "$STOCK" \
 --candidate "$CANDIDATE" > "$OUT/emulation.json"
"$TEST_PYTHON" "$ROOT/tools/check_sm8850_rebuild.py" --stock "$STOCK" --candidate "$CANDIDATE" \
 --runtime "$OUT/runtime.json" > "$OUT/checks.json"
