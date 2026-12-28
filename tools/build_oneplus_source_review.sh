#!/usr/bin/env bash
# Compare public OnePlus sources offline. Exploratory builds must never be loaded.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
REF="$ROOT/references/nx809j-oneplus-source-review"
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK_DIR:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
case "$OUT" in *" "*|*"("*|*")"*) echo "Use an output path without spaces or parentheses" >&2; exit 1;; esac
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$REF/battery" "$OUT/battery"
cp -a "$REF/q6v5" "$OUT/q6v5"
cp -a "$REF/i3c" "$OUT/i3c"
cp -a "$REF/repeater" "$OUT/repeater"
(cd "$OUT/q6v5" && patch -p1 < "$REF/q6v5-adaptation.patch")
for kind in battery q6v5 i3c repeater; do
  M="$OUT/$kind"
  case "$kind" in
    battery)
      name=qti_battery_charger
      flags="-fmacro-prefix-map=$M=../soc-repo/drivers/power/supply -I$M/include -I$KERNEL_SOURCE -DCONFIG_QTI_BATTERY_CHARGER=1 -DCONFIG_QTI_PMIC_GLINK=1 -DCONFIG_QCOM_PANEL_EVENT_NOTIFIER=1 -Wno-error=macro-redefined" ;;
    q6v5)
      name=qcom_q6v5
      flags="-fmacro-prefix-map=$M=../soc-repo/drivers/remoteproc -I$M/include -I$KERNEL_SOURCE -Wno-error=macro-redefined" ;;
    i3c)
      name=i3c-master-msm-geni
      flags="-fmacro-prefix-map=$M=../soc-repo/drivers/i3c/master -I$M -I$ROOT/drivers/msm-geni-serial/include -I$ROOT/drivers/wcd_core_dlkm/include -I$ROOT/drivers/spcom-qualcomm/include -I$KERNEL_SOURCE -Wno-error=macro-redefined" ;;
    repeater)
      name=repeater-qti-pmic-eusb2
      flags="-fmacro-prefix-map=$M=../soc-repo/drivers/usb/repeater -I$ROOT/drivers/phy-msm-m31-eusb2/include -I$KERNEL_SOURCE -DCONFIG_USB_REPEATER=1 -Wno-error=macro-redefined" ;;
  esac
  printf 'obj-m += %s.o\n' "$name" > "$M/Makefile"
  python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$M/providers.symvers" --exclude "$STOCK_DIR/$name.ko" > "$M/symvers.log"
  make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 M="$M" \
    KCFLAGS="$flags" KBUILD_EXTRA_SYMBOLS="$M/providers.symvers" KBUILD_MODPOST_WARN=1 modules > "$M/build.log" 2>&1
  "$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK_DIR/$name.ko" --candidate "$M/$name.ko" > "$M/functions.json" || test "$?" = 1
  "$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK_DIR/$name.ko" --candidate "$M/$name.ko" > "$M/versions.json"
  "$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK_DIR/$name.ko" --candidate "$M/$name.ko" --codetag-lines --named-bss > "$M/runtime.json"
done
echo "Exploratory comparisons only. Never load these modules."
