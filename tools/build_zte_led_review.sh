#!/usr/bin/env bash
# Local review only. This script does not access a device.
set -euo pipefail
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE to the prepared kernel source}"
: "${KERNEL_OUT:?Set KERNEL_OUT to the prepared ARM64 kernel output}"
: "${SYMVERS:?Set SYMVERS to the diagnostic symbol table including zlog bridge exports}"
: "${STOCK:?Set STOCK to the local original zte_led.ko}"
: "${OUT:?Set OUT to a new build directory without spaces}"
ROOT=$(cd "$(dirname "$0")/.." && pwd)
if [[ -e "$OUT" || "$OUT" == *" "* ]]; then
  echo "OUT must be a new directory without spaces" >&2
  exit 1
fi
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT"/drivers/zte_led/{Makefile,zte_led.c} "$OUT/module/"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" M="$OUT/module" ARCH=arm64 LLVM=1 \
  KBUILD_EXTRA_SYMBOLS="$SYMVERS" modules
python3 "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" \
  --candidate "$OUT/module/zte_led.ko" > "$OUT/versions.json"
echo "Local candidate and version report are in $OUT"
