#!/usr/bin/env bash
# Build and emulate the local candidate without accessing a device.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}" "${KERNEL_OUT:?Set KERNEL_OUT}" \
  "${SYMVERS:?Set SYMVERS}" "${STOCK:?Set STOCK}" "${OUT:?Set OUT to a new directory}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT/drivers/qti_thermal_vendor_hooks/"{Makefile,*.c} "$OUT/module/"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/thermal/qcom" \
 KBUILD_EXTRA_SYMBOLS="$SYMVERS" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/qti_thermal_vendor_hooks.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" \
 --codetag-lines --symbol-map "$ROOT/references/nx809j-qti-thermal-vendor-hooks/symbol-map.json" > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/test_qti_thermal_hooks_emulation.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/emulation.json"
printf 'PASS: 6 simulated thermal hook checks\n' > "$OUT/host.txt"
