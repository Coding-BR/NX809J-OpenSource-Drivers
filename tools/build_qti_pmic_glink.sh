#!/usr/bin/env bash
# Build and compare PMIC GLINK locally. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}" "${PROVIDER_DIR:?}"
: "${TEST_PYTHON:=python3}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/qti-pmic-glink" "$OUT/module"
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" --exclude "$STOCK" \
 --provider "rproc_qcom_common=$PROVIDER_DIR/rproc_qcom_common.ko" \
 --provider "pdr_interface=$PROVIDER_DIR/pdr_interface.ko" \
 --inferred ipc_log_context_create=qcom_ipc_logging \
 --inferred ipc_log_context_destroy=qcom_ipc_logging \
 --inferred ipc_log_string=qcom_ipc_logging
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/soc/qcom -I$OUT/module/include -I$KERNEL_SOURCE -DCONFIG_IPC_LOGGING=1 -DCONFIG_QTI_PMIC_GLINK_MODULE=1 -DCONFIG_QCOM_RPROC_COMMON_MODULE=1 -include linux/of.h -Wno-error=macro-redefined" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/qti_pmic_glink.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines --named-bss > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/test_qti_pmic_glink.py" | tee "$OUT/host-test.txt"
