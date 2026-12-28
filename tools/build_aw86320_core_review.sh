#!/usr/bin/env bash
# Build and compare the offline AW86320 diagnostic candidate. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
EXPECTED=0ea02c77294f3cc5eeafb1ae1c47cd4e6e1d9f3491662f17ed26d3da2224fddc
echo "$EXPECTED  $STOCK" | sha256sum --check --status
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
mkdir "$OUT/module"
cp "$ROOT/drivers/aw86320-core/"{Makefile,aw86320_core_review.c} "$OUT/module/"
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" --exclude "$STOCK"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../vendor/qcom/opensource/zte-drivers/aw86320 -fdebug-prefix-map=$OUT/module=../vendor/qcom/opensource/zte-drivers/aw86320" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/aw86320_core_review.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/versions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json" || [ "$?" = 1 ]
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines --named-bss > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/test_aw86320_core_emulation.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/emulation.json"
"$TEST_PYTHON" "$ROOT/tools/compare_aw86320_kcfi.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/kcfi.json"
