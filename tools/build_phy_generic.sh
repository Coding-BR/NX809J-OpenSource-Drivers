#!/usr/bin/env bash
# Offline build and scoped emulation. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set SYMVERS to diagnostic symbol table}"
: "${STOCK:?Set STOCK to original phy-generic.ko}"
: "${OUT:?Set OUT to a new directory}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT/drivers/phy_generic/"{Makefile,phy-generic.c,phy-generic.h} "$OUT/module/"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/usb/phy -DCONFIG_NOP_USB_XCEIV_MODULE=1" \
 KBUILD_EXTRA_SYMBOLS="$SYMVERS" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/phy-generic.ko"
for kind in stock candidate; do
 if [[ $kind == stock ]]; then f=$STOCK; else f=$CANDIDATE; fi
 modprobe --show-modversions "$f" | sort > "$OUT/$kind-versions.txt"
 modprobe --show-exports "$f" | sort > "$OUT/$kind-exports.txt"
done
diff -u "$OUT/"{stock,candidate}-versions.txt
diff -u "$OUT/"{stock,candidate}-exports.txt
"$TEST_PYTHON" "$ROOT/tools/test_phy_generic_register_emulation.py" \
 --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/register-emulation.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" \
 --candidate "$CANDIDATE" > "$OUT/runtime-comparison.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" \
 --candidate "$CANDIDATE" > "$OUT/function-comparison.json"
echo "Version and export CRCs and scoped register emulation passed."
