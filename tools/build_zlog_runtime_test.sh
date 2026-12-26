#!/usr/bin/env bash
# Build only. Never accesses the device.
set -euo pipefail
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set SYMVERS to the diagnostic kernel symbol table}"
: "${BRIDGE_SYMVERS:?Set BRIDGE_SYMVERS to bridge-exports.symvers}"
: "${OUT:?Set OUT to a new absolute directory without spaces}"
: "${TEST:?Set TEST to concurrency, delivery, notify_concurrency or soak}"
[[ "$TEST" = concurrency || "$TEST" = delivery || "$TEST" = notify_concurrency || "$TEST" = soak ]]
[[ "$OUT" = /* && "$OUT" != *" "* && ! -e "$OUT" ]]
ROOT=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p "$OUT"
cp "$ROOT/tests/kernel/zlog_$TEST/Makefile" "$OUT/"
cp "$ROOT/tests/kernel/zlog_$TEST/coding_br_zlog_$TEST.c" "$OUT/"
cp "$ROOT/drivers/zlog_common/zlog_common.h" "$OUT/"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" M="$OUT" ARCH=arm64 LLVM=1 \
  KBUILD_EXTRA_SYMBOLS="$SYMVERS $BRIDGE_SYMVERS" modules
