#!/usr/bin/env bash
# Build and compare locally. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}" "${PROVIDERS:?}"
: "${TEST_PYTHON:=python3}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/pdr_interface" "$OUT/module"
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" \
 --exclude "$STOCK" --provider "qcom_pdr_msg=$PROVIDERS/qcom_pdr_msg.ko" \
 --provider "qmi_helpers=$PROVIDERS/qmi_helpers.ko" --provider "rproc_qcom_common=$PROVIDERS/rproc_qcom_common.ko"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/soc/qcom -I$OUT/module/include -I$OUT/module -I$KERNEL_SOURCE -include $OUT/module/include/linux/soc/qcom/qmi.h -DCONFIG_PDR_INDICATION_NOTIF_TIMEOUT=9000 -DCONFIG_QCOM_PANIC_ON_PDR_NOTIF_TIMEOUT=1" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/pdr_interface.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines --named-bss > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_bug_entries.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/bugs.json"
"$TEST_PYTHON" "$ROOT/tools/test_pdr_interface.py" | tee "$OUT/host-test.txt"
