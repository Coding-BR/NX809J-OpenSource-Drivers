#!/usr/bin/env bash
# Build a partial Synx candidate locally. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${PROVIDER_DIR:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
case "$OUT" in *" "*|*"("*|*")"*) echo "Use an output path without spaces or parentheses" >&2; exit 1;; esac
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/synx-driver" "$OUT/module"
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" --exclude "$STOCK" \
  --provider "msm_hw_fence=$PROVIDER_DIR/msm_hw_fence.ko" \
  --provider "ipclite=$PROVIDER_DIR/ipclite.ko" \
  --provider "rproc_qcom_common=$PROVIDER_DIR/rproc_qcom_common.ko"
M="$OUT/module"
H="$ROOT/drivers/msm-hw-fence"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 M="$M" \
  KCFLAGS="-fmacro-prefix-map=$M=../vendor/qcom/opensource/synx-kernel -I$M/msm/synx -I$M/include/uapi/synx/media -I$H/include -I$H/ext -DCONFIG_QCOM_RPROC_COMMON_MODULE=1 -DCONFIG_QTI_HW_FENCE=1 -DCONFIG_QTI_HW_FENCE_USE_SYNX=1 -DTARGET_SYNX_ENABLE=1" \
  KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$M/synx-driver.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json" || test "$?" = 1
"$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/versions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines --named-bss > "$OUT/runtime.json"
echo "Partial candidate built. Review differences before any use."
