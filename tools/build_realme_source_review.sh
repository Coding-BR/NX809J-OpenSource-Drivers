#!/usr/bin/env bash
# Exploratory comparisons only. The battery build has an unresolved symbol.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
REF="$ROOT/references/nx809j-realme-source-review"
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK_DIR:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
case "$OUT" in *" "*|*"("*|*")"*) echo "Use an output path without spaces or parentheses" >&2; exit 1;; esac
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
mkdir "$OUT/irq" "$OUT/battery"
cp "$REF/msm_show_resume_irq.c" "$OUT/irq/"
cp "$REF/qti_battery_charger.c" "$OUT/battery/"
(cd "$OUT/irq" && patch -p1 < "$REF/irq-trial.patch")
(cd "$OUT/battery" && patch -p1 < "$REF/battery-trial.patch")
mkdir -p "$OUT/battery/include/linux/soc/qcom"
for name in battery_charger.h panel_event_notifier.h qti_pmic_glink.h; do
  cp "$REF/realme-$name" "$OUT/battery/include/linux/soc/qcom/$name"
done
for kind in irq battery; do
  M="$OUT/$kind"
  if [[ "$kind" == irq ]]; then
    name=msm_show_resume_irq
    flags="-fmacro-prefix-map=$M=../soc-repo/drivers/irqchip -I$KERNEL_SOURCE -Wno-error=macro-redefined"
  else
    name=qti_battery_charger
    flags="-fmacro-prefix-map=$M=../soc-repo/drivers/power/supply -I$M/include -I$KERNEL_SOURCE -DCONFIG_QTI_BATTERY_CHARGER=1 -DCONFIG_QTI_PMIC_GLINK=1 -DCONFIG_QCOM_PANEL_EVENT_NOTIFIER=1 -Wno-error=macro-redefined"
  fi
  printf 'obj-m += %s.o\n' "$name" > "$M/Makefile"
  python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$M/providers.symvers" --exclude "$STOCK_DIR/$name.ko"
  make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 M="$M" \
    KCFLAGS="$flags" KBUILD_EXTRA_SYMBOLS="$M/providers.symvers" KBUILD_MODPOST_WARN=1 modules > "$M/build.log" 2>&1
  "$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK_DIR/$name.ko" --candidate "$M/$name.ko" > "$M/functions.json" || test "$?" = 1
  "$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK_DIR/$name.ko" --candidate "$M/$name.ko" --codetag-lines --named-bss > "$M/runtime.json"
  "$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK_DIR/$name.ko" --candidate "$M/$name.ko" > "$M/versions.json"
done
echo "Exploratory results only. Never load these modules."
