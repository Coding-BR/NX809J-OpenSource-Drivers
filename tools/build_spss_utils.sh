#!/usr/bin/env bash
# Build and compare SPSS utilities locally. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${PROVIDER_DIR:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
case "$OUT" in *" "*|*"("*|*")"*) echo "Use an output path without spaces or parentheses" >&2; exit 1;; esac
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/spss-utils" "$OUT/module"
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" \
  --exclude "$STOCK" --provider "qcom_spss=$PROVIDER_DIR/qcom_spss.ko" \
  --provider "rproc_qcom_common=$PROVIDER_DIR/rproc_qcom_common.ko"
M="$OUT/module"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 M="$M" \
  KCFLAGS="-fmacro-prefix-map=$M=../vendor/qcom/opensource/spu-kernel/drivers -I$M/include -DCONFIG_QCOM_SPSS_MODULE=1 -DCONFIG_QCOM_RPROC_COMMON_MODULE=1" \
  KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$M/spss_utils.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines --named-bss > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/test_spss_utils.py" | tee "$OUT/host-test.txt"
