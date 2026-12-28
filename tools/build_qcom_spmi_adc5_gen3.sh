#!/usr/bin/env bash
# Build and compare the ADC driver locally. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${PROVIDER_DIR:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/qcom-spmi-adc5-gen3" "$OUT/module"
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" --exclude "$STOCK" \
 --provider "qcom-vadc-common=$PROVIDER_DIR/qcom-vadc-common.ko" \
 --inferred ipc_log_context_create=qcom_ipc_logging --inferred ipc_log_context_destroy=qcom_ipc_logging \
 --inferred ipc_log_string=qcom_ipc_logging
H="$OUT/module/include"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/iio/adc -I$H -include $H/linux/iio/adc/qcom-vadc-common.h -include $H/dt-bindings/iio/qcom,spmi-vadc.h -DCONFIG_IPC_LOGGING=1 -DCONFIG_QCOM_SPMI_ADC5_GEN3_MODULE=1" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/qcom-spmi-adc5-gen3.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines --named-bss > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/test_qcom_spmi_adc5_gen3.py" | tee "$OUT/host-test.txt"
