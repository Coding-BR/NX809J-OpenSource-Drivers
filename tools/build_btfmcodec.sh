#!/usr/bin/env bash
# Build and compare Bluetooth/FM codec with verified layout normalization.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${PROVIDER_DIR:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/btfmcodec" "$OUT/module"
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" --exclude "$STOCK" \
 --source-verified "$ROOT/validation/kernel-provider-batch-abis.json" \
 --source-verified "$ROOT/validation/smmu-generic-kernel-provider-abis.json" \
 --source-verified "$ROOT/validation/ipc-kernel-provider-abis.json" \
 --source-verified "$ROOT/validation/btfmcodec-kernel-abis.json" \
 --provider "rproc_qcom_common=$PROVIDER_DIR/rproc_qcom_common.ko"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../vendor/qcom/opensource/bt-kernel/btfmcodec -fdebug-prefix-map=$OUT/module=../vendor/qcom/opensource/bt-kernel/btfmcodec -I$OUT/module/include -DCONFIG_QCOM_RPROC_COMMON_MODULE=1" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/btfmcodec.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_reordered_layout.py" --stock "$STOCK" --candidate "$CANDIDATE" \
 --anonymous-rodata-map "$OUT/module/anonymous-rodata-map.json" > "$OUT/layout.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines --named-bss \
 --anonymous-rodata-map "$OUT/module/anonymous-rodata-map.json" > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_symbol_order_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" \
 --anonymous-rodata-map "$OUT/module/anonymous-rodata-map.json" --require-match > "$OUT/mapped-runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/test_btfmcodec.py" | tee "$OUT/host-test.txt"
