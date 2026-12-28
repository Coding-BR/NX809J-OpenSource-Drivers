#!/usr/bin/env bash
# Build and compare a local USB PHY candidate. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${DRIVER:?}" "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
case "$DRIVER" in
  phy-msm-m31-eusb2|phy-msm-ssusb-qmp) ;;
  *) echo "Unsupported driver: $DRIVER" >&2; exit 2 ;;
esac
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/$DRIVER" "$OUT/module"
providers=()
if [[ "$DRIVER" == phy-msm-m31-eusb2 ]]; then
  : "${PROVIDERS:?}"
  providers+=(--provider "repeater=$PROVIDERS/repeater.ko" --inferred qcom_scm_io_writel=qcom-scm)
fi
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" \
  --exclude "$STOCK" "${providers[@]}"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
  M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/usb/phy -I$OUT/module/include -I$KERNEL_SOURCE -DCONFIG_QCOM_SCM=1 -DCONFIG_USB_REPEATER=1 -DCONFIG_USB_DWC3_MSM=1" \
  KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/$DRIVER.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines --named-bss > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/test_usb_phy.py" "$DRIVER" | tee "$OUT/host-test.txt"
