#!/usr/bin/env bash
# Build and test locally only. Never loads a module or accesses the device.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE to the prepared kernel source}"
: "${KERNEL_OUT:?Set KERNEL_OUT to the prepared kernel output}"
: "${SYMVERS:?Set SYMVERS to the diagnostic kernel symbol versions}"
: "${STOCK:?Set STOCK to the extracted stock boot_stats.ko}"
: "${OUT:?Set OUT to a new output directory}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT must not exist" >&2; exit 1; }
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT/drivers/boot_stats/"{Makefile,boot_stats.c} "$OUT/module/"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
  KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
  KBUILD_EXTRA_SYMBOLS="$SYMVERS" modules 2>&1 | tee "$OUT/build.log"
modprobe --show-modversions "$STOCK" | sort > "$OUT/stock-versions.txt"
modprobe --show-modversions "$OUT/module/boot_stats.ko" | sort > "$OUT/candidate-versions.txt"
diff -u "$OUT/stock-versions.txt" "$OUT/candidate-versions.txt"
cc -std=c11 -Wall -Wextra -Werror -fsanitize=undefined \
  "$ROOT/drivers/boot_stats/tests/test_boot_stats.c" -o "$OUT/host-test"
"$OUT/host-test" | tee "$OUT/host-test.txt"
"$TEST_PYTHON" "$ROOT/tools/test_boot_stats_arm64.py" \
  --stock "$STOCK" --candidate "$OUT/module/boot_stats.ko" > "$OUT/arm64.json"
echo "Local CRC and ARM64 simulation checks passed."
