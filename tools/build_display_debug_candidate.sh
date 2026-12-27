#!/usr/bin/env bash
# Offline builds only. No signing, loading or device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
MODULE=${1:?Pass a module name}
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set diagnostic symbol table}"
: "${STOCK:?Set original module}"
: "${OUT:?Set a new output directory}"
: "${TEST_PYTHON:=python3}"
case "$MODULE" in
 eud) DIR=eud; SOURCE_DIR=drivers/soc/qcom ;;
 lt9611uxc) DIR=lt9611uxc; SOURCE_DIR=drivers/gpu/drm/bridge ;;
 spmi-pmic-arb-debug) DIR=spmi_pmic_arb_debug; SOURCE_DIR=drivers/spmi ;;
 thermal_config) DIR=thermal_config; SOURCE_DIR=drivers/thermal/qcom ;;
 *) exit 2 ;;
esac
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
"$TEST_PYTHON" "$ROOT/tools/verify_display_debug_sources.py" --module "$MODULE" --kernel "$KERNEL_SOURCE"
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/$DIR/." "$OUT/module/"
if [[ "$MODULE" == eud ]]; then
 "$TEST_PYTHON" "$ROOT/tools/prepare_eud_symvers.py" --symbols "$SYMVERS" --stock "$STOCK" --output "$OUT/providers.symvers"
else
 cp "$SYMVERS" "$OUT/providers.symvers"
fi
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/$SOURCE_DIR -fdebug-prefix-map=$OUT/module=../soc-repo/$SOURCE_DIR" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
"$TEST_PYTHON" "$ROOT/tools/audit_display_debug_candidate.py" --module "$MODULE" --stock "$STOCK" \
 --candidate "$OUT/module/$MODULE.ko" > "$OUT/audit.json"
echo "Offline comparison passed. Review audit.json."
