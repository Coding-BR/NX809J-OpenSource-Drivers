#!/usr/bin/env bash
# Offline build and scoped comparison. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set SYMVERS to diagnostic symbol table}"
: "${STOCK:?Set STOCK to original leds-qcom-lpg.ko}"
: "${OUT:?Set OUT to a new directory}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT/drivers/leds_qcom_lpg/"{Makefile,leds-qcom-lpg.c} "$OUT/module/"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/leds/rgb" \
 KBUILD_EXTRA_SYMBOLS="$SYMVERS" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/leds-qcom-lpg.ko"
for kind in stock candidate; do
 if [[ $kind == stock ]]; then f=$STOCK; else f=$CANDIDATE; fi
 modprobe --show-modversions "$f" | sort > "$OUT/$kind-versions.txt"
done
diff -u "$OUT/"{stock,candidate}-versions.txt
python3 "$ROOT/tools/test_leds_qcom_lpg.py" | tee "$OUT/host-test.txt"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" \
 --candidate "$CANDIDATE" > "$OUT/function-comparison.json"
echo "Build and host tests passed. Sign locally before running audit_lpg_scoped.py."
