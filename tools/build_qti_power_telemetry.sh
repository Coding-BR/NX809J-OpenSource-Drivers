#!/usr/bin/env bash
# Build and compare Qualcomm power telemetry locally. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${QPTF_PROVIDER:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
NAME=$(basename "$0" .sh)
NAME=${NAME#build_}
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/$NAME" "$OUT/module"
args=(--input "$SYMVERS" --output "$OUT/providers.symvers" --exclude "$STOCK" --provider "qptf=$QPTF_PROVIDER")
for symbol in ipc_log_string ipc_log_context_create ipc_log_context_destroy; do
 if modprobe --show-modversions "$STOCK" | grep -qE "[[:space:]]$symbol$"; then
  args+=(--inferred "$symbol=qcom_ipc_logging")
 fi
done
if [ "$NAME" = qti_ptd_share ]; then
 for symbol in qcom_smem_is_available qcom_smem_alloc qcom_smem_get; do
  args+=(--inferred "$symbol=smem")
 done
fi
python3 "$ROOT/tools/prepare_module_symvers.py" "${args[@]}"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/powercap/qcom -I$OUT/module/include -I$ROOT/drivers/altmode_glink/include -I$OUT/module -I$KERNEL_SOURCE -DCONFIG_QCOM_POWER_TELEMETRY_FRAMEWORK=1 -DCONFIG_IPC_LOGGING=1" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/$NAME.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/test_$NAME.py" | tee "$OUT/host-test.txt"
