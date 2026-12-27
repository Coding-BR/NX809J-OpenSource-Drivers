#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Compile a Qualcomm QRTR provider solely to inspect its generated CRCs.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
test -n "$KERNEL_SOURCE" && test -n "$KERNEL_OUT" && test -n "$SYMVERS" && test -n "$OUT"
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
case "$1" in
  crisp) hash=f842213bf176fdc397eba1a937147899b7fb59153640594f8b6b15fa145360fa ;;
  lineage) hash=a1b94ea3878231dfbd99e95fb00b2d5c44ffc869dad871b4e8a36da4cf6bfa57 ;;
  *) echo "Choose crisp or lineage" >&2; exit 1 ;;
esac
SOURCE="$ROOT/references/nx809j-qrtr-smd/provider/af_qrtr_$1.c"
UAPI="$ROOT/references/nx809j-qrtr-smd/provider/qrtr_uapi.h"
echo "$hash  $SOURCE" | sha256sum --check --status
echo "ad1d6267d93df023b150e02357382646a14e44c7a2f651581de5e34e01965cb5  $UAPI" | sha256sum --check --status
mkdir -p "$OUT/include/linux"
OUT=$(cd "$OUT" && pwd)
cp "$SOURCE" "$OUT/af_qrtr.c"
cp "$UAPI" "$OUT/qrtr_uapi.h"
cp "$ROOT/drivers/qrtr_smd/qrtr.h" "$OUT/"
cp "$ROOT/drivers/qti_dynamic_hw_trip/include/linux/ipc_logging.h" "$OUT/include/linux/"
printf 'obj-m += af_qrtr.o\nccflags-y += -I$(src)/include -include $(src)/qrtr_uapi.h -include linux/of.h -DCONFIG_QRTR_NODE_ID=1 -DCONFIG_QRTR_WAKEUP_MS=1000\n' > "$OUT/Makefile"
awk '$2 !~ /^qrtr_/' "$SYMVERS" > "$OUT/providers.symvers"
# The node ID and timeout are compilation defaults for this type probe only.
# The full network provider has unresolved imports and must never be loaded.
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
  KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT" KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" \
  KBUILD_MODPOST_WARN=1 modules 2>&1 | tee "$OUT/build.log"
echo "Offline provider probe only. Never load this module."
