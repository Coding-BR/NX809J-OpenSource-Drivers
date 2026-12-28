#!/usr/bin/env bash
# Offline diagnostic build and comparison. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
echo "fc7cb7e75899d1a3d8c405b46c6b6eeda29042ccf2947a1b9209377bf2a6f2fe  $STOCK" | sha256sum --check --status
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
mkdir "$OUT/module"
cp "$ROOT/drivers/qpace-drv/"{Makefile,qpace.c,qpace.h,qpace-constants.h,qpace-reg-accessors.h} "$OUT/module/"
"$TEST_PYTHON" "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" --exclude "$STOCK"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../vendor/qcom/opensource/qpace -fdebug-prefix-map=$OUT/module=../vendor/qcom/opensource/qpace" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/qpace_drv.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/versions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json" || [ "$?" = 1 ]
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines --named-bss > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_metadata.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/metadata.json"
"$TEST_PYTHON" "$ROOT/tools/test_qpace_offline.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/emulation.json"
