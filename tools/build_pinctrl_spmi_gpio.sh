#!/usr/bin/env bash
# Offline build only. No signing, loading or device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set diagnostic symbol table}"
: "${STOCK:?Set original pinctrl-spmi-gpio.ko}"
: "${OUT:?Set a new output directory}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
"$TEST_PYTHON" "$ROOT/tools/verify_pinctrl_spmi_gpio_sources.py"
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/pinctrl_spmi_gpio/." "$OUT/module/"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/pinctrl/qcom -fdebug-prefix-map=$OUT/module=../soc-repo/drivers/pinctrl/qcom" \
 KBUILD_EXTRA_SYMBOLS="$SYMVERS" modules 2>&1 | tee "$OUT/build.log"
"$TEST_PYTHON" "$ROOT/tools/audit_pinctrl_spmi_gpio.py" --stock "$STOCK" \
 --candidate "$OUT/module/pinctrl-spmi-gpio.ko" > "$OUT/audit.json"
echo "Offline runtime comparison passed. Review audit.json."
