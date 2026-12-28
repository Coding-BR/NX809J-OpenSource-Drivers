#!/usr/bin/env bash
# Build and compare locally. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${PROVIDERS:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/glink_probe" "$OUT/module"
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" --exclude "$STOCK" \
 --provider "qcom_glink_smem=$PROVIDERS/qcom_glink_smem.ko" --provider "qcom_glink_spss=$PROVIDERS/qcom_glink_spss.ko" \
 --provider "qcom_glink=$PROVIDERS/qcom_glink.ko" --provider "rproc_qcom_common=$PROVIDERS/rproc_qcom_common.ko" \
 --inferred ipc_log_string=qcom_ipc_logging --inferred ipc_log_context_create=qcom_ipc_logging --inferred ipc_log_context_destroy=qcom_ipc_logging
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/soc/qcom -I$OUT/module/include -I$OUT/module -I$KERNEL_SOURCE -include $OUT/module/include/linux/rpmsg/qcom_glink.h -DCONFIG_IPC_LOGGING=1 -DCONFIG_QCOM_RPROC_COMMON=1 -DCONFIG_RPMSG_QCOM_GLINK=1 -DCONFIG_RPMSG_QCOM_GLINK_SMEM=1 -DCONFIG_RPMSG_QCOM_GLINK_SPSS=1" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/glink_probe.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/test_glink_probe.py" | tee "$OUT/host-test.txt"
