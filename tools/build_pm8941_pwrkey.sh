#!/usr/bin/env bash
# Offline build and scoped comparison. Does not load or install modules.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set diagnostic symbol table}"
: "${STOCK:?Set original pm8941-pwrkey.ko}"
: "${OUT:?Set a new output directory}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
"$TEST_PYTHON" "$ROOT/tools/verify_pm8941_pwrkey_source.py"
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT/drivers/pm8941_pwrkey/"{Makefile,*.c} "$OUT/module/"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/input/misc -fdebug-prefix-map=$OUT/module=../soc-repo/drivers/input/misc" \
 KBUILD_EXTRA_SYMBOLS="$SYMVERS" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/pm8941-pwrkey.ko"
"$TEST_PYTHON" "$ROOT/tools/test_pm8941_pwrkey.py" --stock "$STOCK" \
 --candidate "$CANDIDATE" > "$OUT/emulation.json"
"$TEST_PYTHON" "$ROOT/tools/compare_pm8941_pwrkey_kcfi.py" --stock "$STOCK" \
 --candidate "$CANDIDATE" > "$OUT/kcfi.json"
"$TEST_PYTHON" "$ROOT/tools/audit_pm8941_pwrkey.py" --stock "$STOCK" \
 --candidate "$CANDIDATE" --emulation "$OUT/emulation.json" > "$OUT/audit.json"
echo "Offline candidate and reports ready. Review audit.json."
