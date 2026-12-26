#!/usr/bin/env bash
# Build and compare locally. This script never accesses a device.
set -euo pipefail
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE to the prepared kernel source}"
: "${KERNEL_OUT:?Set KERNEL_OUT to the prepared ARM64 kernel output}"
: "${SYMVERS:?Set SYMVERS to the diagnostic kernel symbol table}"
: "${STOCK:?Set STOCK to the local original zte_ir.ko}"
: "${OUT:?Set OUT to a new build directory without spaces}"
ROOT=$(cd "$(dirname "$0")/.." && pwd)
if [[ -e "$OUT" ]]; then
  echo "OUT must be a new directory" >&2
  exit 1
fi
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT"/drivers/zte_ir/{Makefile,zte_ir.c} "$OUT/module/"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" M="$OUT/module" ARCH=arm64 LLVM=1 \
  KBUILD_EXTRA_SYMBOLS="$SYMVERS" modules
python3 "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" \
  --candidate "$OUT/module/zte_ir.ko" > "$OUT/versions.json"
echo "Local candidate and version report are in $OUT"
