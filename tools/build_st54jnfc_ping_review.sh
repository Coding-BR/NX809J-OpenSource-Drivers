#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Build an isolated diagnostic object without registering an I2C driver.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT must be a new directory" >&2; exit 1; }
echo "d07884f1bb01aecf30be9d7351000d5066de6b15845b5cab617cdbe89a02c068  $STOCK" | sha256sum --check --status
mkdir -p "$OUT"
OUT=$(cd "$OUT" && pwd)
M="$OUT/module"
cp -a "$ROOT/drivers/st54jnfc" "$M"
"$TEST_PYTHON" "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" \
  --output "$OUT/providers.symvers" --exclude "$STOCK"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
  KBUILD_GENDWARFKSYMS_STABLE=1 M="$M" \
  KCFLAGS="-fmacro-prefix-map=$M=../soc-repo/drivers/nfc/st54j -fdebug-prefix-map=$M=../soc-repo/drivers/nfc/st54j" \
  KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules > "$OUT/build.log" 2>&1
"$TEST_PYTHON" "$ROOT/tools/test_st54jnfc_ping_emulation.py" --stock "$STOCK" \
  --candidate "$M/st54jnfc_ping_review.ko" > "$OUT/ping.json"
echo "Diagnostic ping object only. No device driver is registered."
