#!/usr/bin/env bash
# Offline build and strict comparison. No device access.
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
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/leds/rgb -fdebug-prefix-map=$OUT/module=../soc-repo/drivers/leds/rgb" \
 KBUILD_EXTRA_SYMBOLS="$SYMVERS" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/leds-qcom-lpg.ko"
for kind in stock candidate; do
 if [[ $kind == stock ]]; then f=$STOCK; else f=$CANDIDATE; fi
 modprobe --show-modversions "$f" | sort > "$OUT/$kind-versions.txt"
done
diff -u "$OUT/"{stock,candidate}-versions.txt
"$TEST_PYTHON" "$ROOT/tools/test_leds_qcom_lpg.py" | tee "$OUT/host-test.txt"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" \
 --candidate "$CANDIDATE" > "$OUT/function-comparison.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" \
 --codetag-lines --named-bss --symbol-map "$ROOT/drivers/leds_qcom_lpg/symbol-map.json" > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/test_leds_qcom_lpg_emulation.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/emulation.json"
"$TEST_PYTHON" "$ROOT/tools/check_sm8850_rebuild.py" --stock "$STOCK" --candidate "$CANDIDATE" \
 --runtime "$OUT/runtime.json" > "$OUT/checks.json"
