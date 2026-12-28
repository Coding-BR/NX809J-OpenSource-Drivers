#!/usr/bin/env bash
# Build the local candidate. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}" "${PROVIDER_DIR:?}"
: "${TEST_PYTHON:=python3}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
mkdir "$OUT/module"
cp "$ROOT/drivers/aw882xx_dlkm/"*.{c,h} "$ROOT/drivers/aw882xx_dlkm/Makefile" "$OUT/module/"
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" \
 --exclude "$STOCK" --provider "smartpa_stat_dlkm=$PROVIDER_DIR/smartpa_stat_dlkm.ko"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../vendor/qcom/opensource/audio-kernel/dsp/aw882xx" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/aw882xx_dlkm.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines --named-bss > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/test_aw882xx_dlkm.py" | tee "$OUT/host-test.txt"
