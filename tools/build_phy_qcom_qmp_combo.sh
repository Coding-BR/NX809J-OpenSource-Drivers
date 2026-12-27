#!/usr/bin/env bash
# Offline experimental build. Never loads or installs a module.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set diagnostic symbol table}"
: "${STOCK:?Set original phy-qcom-qmp-combo.ko}"
: "${OUT:?Set a new output directory}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
"$TEST_PYTHON" "$ROOT/tools/verify_phy_qcom_qmp_combo_sources.py"
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT/drivers/phy_qcom_qmp_combo/"{Makefile,*.c,*.h} "$OUT/module/"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/phy/qualcomm -fdebug-prefix-map=$OUT/module=../soc-repo/drivers/phy/qualcomm" \
 KBUILD_EXTRA_SYMBOLS="$SYMVERS" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/phy-qcom-qmp-combo.ko"
"$TEST_PYTHON" "$ROOT/tools/extract_phy_qcom_qmp_combo_data.py" --stock "$STOCK" \
 --output "$ROOT/drivers/phy_qcom_qmp_combo/phy-qcom-qmp-combo-sm8850-data.h" --check
"$TEST_PYTHON" "$ROOT/tools/verify_phy_qcom_qmp_combo_data.py" --stock "$STOCK" \
 --candidate "$CANDIDATE" > "$OUT/data-check.json"
"$TEST_PYTHON" "$ROOT/tools/test_phy_qcom_qmp_combo.py" --stock "$STOCK" \
 --candidate "$CANDIDATE" > "$OUT/emulation.json"
"$TEST_PYTHON" "$ROOT/tools/test_phy_qcom_qmp_combo_clock.py" --stock "$STOCK" \
 --candidate "$CANDIDATE" > "$OUT/clock-test.json"
"$TEST_PYTHON" "$ROOT/tools/test_phy_qcom_qmp_combo_usb.py" --stock "$STOCK" \
 --candidate "$CANDIDATE" > "$OUT/usb-test.json"
"$TEST_PYTHON" "$ROOT/tools/test_phy_qcom_qmp_combo_common.py" --stock "$STOCK" \
 --candidate "$CANDIDATE" > "$OUT/common-test.json"
"$TEST_PYTHON" "$ROOT/tools/test_phy_qcom_qmp_combo_lifecycle.py" --stock "$STOCK" \
 --candidate "$CANDIDATE" > "$OUT/lifecycle-test.json"
"$TEST_PYTHON" "$ROOT/tools/test_phy_qcom_qmp_combo_dp.py" --stock "$STOCK" \
 --candidate "$CANDIDATE" > "$OUT/dp-test.json"
"$TEST_PYTHON" "$ROOT/tools/test_phy_qcom_qmp_combo_runtime.py" --stock "$STOCK" \
 --candidate "$CANDIDATE" > "$OUT/runtime-test.json"
"$TEST_PYTHON" "$ROOT/tools/audit_phy_qcom_qmp_combo.py" --stock "$STOCK" \
 --candidate "$CANDIDATE" --emulation "$OUT/emulation.json" > "$OUT/audit.json"
echo "Experimental candidate built and scoped checks completed. Review audit.json."
