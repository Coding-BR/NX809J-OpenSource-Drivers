#!/usr/bin/env bash
# Build and compare the LPM monitor locally. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${QMI_PROVIDER:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/qcom_lpm_monitor" "$OUT/module"
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" \
 --exclude "$STOCK" --provider "qmi_helpers=$QMI_PROVIDER"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module/core=../soc-repo/drivers/soc/qcom -fmacro-prefix-map=$OUT/module=../soc-repo/drivers/soc/qcom -I$OUT/module/include -I$OUT/module -I$KERNEL_SOURCE -DCONFIG_QCOM_LPM_MONITOR=1" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/qcom_lpm_monitor.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/test_qcom_lpm_monitor.py" | tee "$OUT/host-test.txt"
