#!/usr/bin/env bash
# Build only. Does not access a device.
set -euo pipefail
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set SYMVERS to the diagnostic kernel symbol table}"
: "${BRIDGE_SYMVERS:?Set BRIDGE_SYMVERS to bridge-exports.symvers}"
: "${OUT:?Set OUT to a new absolute directory without spaces}"
ROOT=$(cd "$(dirname "$0")/.." && pwd)
[[ "$OUT" = /* && "$OUT" != *" "* && ! -e "$OUT" ]]
mkdir -p "$OUT"
cp "$ROOT"/tests/kernel/zlog_notify/{Makefile,coding_br_zlog_notify.c} "$OUT/"
cp "$ROOT/drivers/zlog_common/zlog_common.h" "$OUT/"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" M="$OUT" ARCH=arm64 LLVM=1 \
  KBUILD_EXTRA_SYMBOLS="$SYMVERS $BRIDGE_SYMVERS" modules
