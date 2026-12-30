#!/usr/bin/env bash
# Build and compare RMNET control locally. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${PROVIDER_DIR:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
case "$OUT" in *" "*|*"("*|*")"*) echo "Use an output path without spaces or parentheses" >&2; exit 1;; esac
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/rmnet-ctl" "$OUT/module"
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" --exclude "$STOCK" \
  --source-verified "$ROOT/validation/kernel-provider-batch-abis.json" \
  --source-verified "$ROOT/validation/ipc-kernel-provider-abis.json" \
  --source-verified "$ROOT/validation/sm8850-vendor-provider-batch-abis.json" \
  --source-verified "$ROOT/validation/rmnet_ctl-kernel-abis.json" \
  --provider "ipam=$PROVIDER_DIR/ipam.ko" \
  --inferred ipc_log_context_create=qcom_ipc_logging --inferred ipc_log_context_destroy=qcom_ipc_logging \
  --inferred ipc_log_string=qcom_ipc_logging
M="$OUT/module"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 M="$M" \
  KCFLAGS="-fmacro-prefix-map=$M=../vendor/qcom/opensource/datarmnet/core -fdebug-prefix-map=$M=../vendor/qcom/opensource/datarmnet/core -I$M/include -DCONFIG_RMNET_LA_PLATFORM=1 -DCONFIG_IPC_LOGGING=1" \
  KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$M/rmnet_ctl.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines --named-bss > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_symbol_order_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" \
  --anonymous-rodata-map "$ROOT/drivers/rmnet-ctl/anonymous-rodata-map.json" --require-match > "$OUT/mapped-runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_reordered_layout.py" --stock "$STOCK" --candidate "$CANDIDATE" \
  --anonymous-rodata-map "$ROOT/drivers/rmnet-ctl/anonymous-rodata-map.json" > "$OUT/layout.json"
"$TEST_PYTHON" "$ROOT/tools/test_rmnet_ctl.py" | tee "$OUT/host-test.txt"
