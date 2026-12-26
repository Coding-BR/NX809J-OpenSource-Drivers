#!/usr/bin/env bash
# Build only. This script never installs or loads a kernel module.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE to the prepared kernel source}"
: "${KERNEL_OUT:?Set KERNEL_OUT to its prepared output directory}"
: "${SYMVERS:?Set SYMVERS to the diagnostic kernel Module.symvers}"
: "${STOCK:?Set STOCK to the original zte_power_supply.ko}"
: "${OUT:?Set OUT to a new output directory}"
if [[ -e "$OUT" ]]; then
  echo "OUT must not exist" >&2
  exit 1
fi
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
SOURCE_VARIANT="${SOURCE_VARIANT:-abi}"
case "$SOURCE_VARIANT" in
  abi) cp "$ROOT/variants/abi/zte_power_supply/"{Makefile,zte_power_supply.c} "$OUT/module/" ;;
  u30) cp "$ROOT/variants/u30-reference/zte_power_supply/"{Makefile,zte_power_supply.c,zte_power_supply_types.h} "$OUT/module/" ;;
  *) echo "SOURCE_VARIANT must be abi or u30" >&2; exit 1 ;;
esac
# Do not feed the module's own exports back into modpost.
modprobe --show-exports "$STOCK" | awk '{print $2}' > "$OUT/stock-exports.txt"
awk 'NR==FNR {omit[$1]=1; next} !($2 in omit)' \
  "$OUT/stock-exports.txt" "$SYMVERS" > "$OUT/kernel-filtered.symvers"
# Android kABI stability rules are applied by gendwarfksyms when enabled.
# Set STABLE=0 to reproduce the earlier diagnostic build.
STABLE="${STABLE:-1}"
stable_args=()
case "$STABLE" in
  1) stable_args+=(KBUILD_GENDWARFKSYMS_STABLE=1) ;;
  0) ;;
  *) echo "STABLE must be 0 or 1" >&2; exit 1 ;;
esac
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 "${stable_args[@]}" \
  M="$OUT/module" KBUILD_SYMTYPES=1 \
  KBUILD_EXTRA_SYMBOLS="$OUT/kernel-filtered.symvers" modules 2>&1 | tee "$OUT/build.log"
