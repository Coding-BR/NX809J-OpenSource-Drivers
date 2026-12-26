#!/usr/bin/env bash
# Local build only. Never accesses the device.
set -euo pipefail
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set SYMVERS to the diagnostic symbol table}"
: "${STOCK:?Set STOCK to the original zte_misc.ko}"
: "${OUT:?Set OUT to a new directory without spaces}"
ROOT=$(cd "$(dirname "$0")/.." && pwd)
[[ ! -e "$OUT" && "$OUT" != *" "* ]] || { echo "Invalid OUT" >&2; exit 1; }
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT"/drivers/zte_misc/{Makefile,zte_misc.c,zte_misc.h} "$OUT/module/"
grep -vE '[[:space:]](zte_misc_register_callback|zte_misc_get_node_val|zte_poweroff_charging_status)[[:space:]]' \
  "$SYMVERS" > "$OUT/diagnostic.symvers"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" M="$OUT/module" ARCH=arm64 LLVM=1 \
  KBUILD_SYMTYPES=1 KBUILD_EXTRA_SYMBOLS="$OUT/diagnostic.symvers" modules
python3 "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" \
  --candidate "$OUT/module/zte_misc.ko" > "$OUT/versions.json"
python3 "$ROOT/tools/compare_zte_misc_exports.py" --stock "$STOCK" \
  --candidate "$OUT/module/zte_misc.ko" > "$OUT/exports.json"
