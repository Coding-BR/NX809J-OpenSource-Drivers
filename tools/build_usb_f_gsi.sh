#!/usr/bin/env bash
# Build and compare the USB GSI function locally. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}" "${PROVIDER_DIR:?}"
: "${TEST_PYTHON:=python3}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/usb-f-gsi" "$OUT/module"
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" --exclude "$STOCK" \
 --provider "dwc3-msm=$PROVIDER_DIR/dwc3-msm.ko" \
 --inferred ipc_log_context_create=qcom_ipc_logging \
 --inferred ipc_log_context_destroy=qcom_ipc_logging \
 --inferred ipc_log_string=qcom_ipc_logging
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/usb/gadget/function -I$OUT/module/include -I$KERNEL_SOURCE -DCONFIG_IPC_LOGGING=1 -DCONFIG_USB_DWC3_MSM_MODULE=1 -DCONFIG_USB_F_GSI_MODULE=1" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/usb_f_gsi.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines --named-bss > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/test_usb_f_gsi.py" | tee "$OUT/host-test.txt"
