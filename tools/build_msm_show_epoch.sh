#!/usr/bin/env bash
# Local build and tests only. Never accesses a device.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE to the prepared kernel source}"
: "${KERNEL_OUT:?Set KERNEL_OUT to the prepared kernel output}"
: "${SYMVERS:?Set SYMVERS to the diagnostic symbol versions}"
: "${STOCK:?Set STOCK to the extracted stock msm_show_epoch.ko}"
: "${OUT:?Set OUT to a new output directory}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT must not exist" >&2; exit 1; }
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT/drivers/msm_show_epoch/"{Makefile,msm_show_epoch.c} "$OUT/module/"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
  KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
  KBUILD_EXTRA_SYMBOLS="$SYMVERS" modules 2>&1 | tee "$OUT/build.log"
modprobe --show-modversions "$STOCK" | sort > "$OUT/stock-versions.txt"
modprobe --show-modversions "$OUT/module/msm_show_epoch.ko" | sort > "$OUT/candidate-versions.txt"
diff -u "$OUT/stock-versions.txt" "$OUT/candidate-versions.txt"
cc -std=c11 -Wall -Wextra -Werror -fsanitize=undefined \
  "$ROOT/drivers/msm_show_epoch/tests/test_msm_show_epoch.c" -o "$OUT/host-test"
"$OUT/host-test" | tee "$OUT/host-test.txt"
"$TEST_PYTHON" "$ROOT/tools/test_msm_show_epoch_arm64.py" \
  --stock "$STOCK" --candidate "$OUT/module/msm_show_epoch.ko" > "$OUT/arm64.json"
echo "Local CRC, host and ARM64 simulation checks passed."
