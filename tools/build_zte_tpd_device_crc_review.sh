#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Rebuild the kernel CRC evidence locally. No device operations.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK_DIR:?}" "${REFERENCE_CANDIDATE:?}" "${OUT:?}"
[[ ! -e "$OUT" ]] || { echo "Expected a new output directory" >&2; exit 1; }
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a --reflink=auto "$KERNEL_OUT" "$OUT/kernel-out"
python3 "$ROOT/tools/build_kernel_import_crcs.py" --jobs 1 --kernel "$KERNEL_SOURCE" \
  --build "$OUT/kernel-out" --stock "$STOCK_DIR/zte_tpd.ko" \
  --plan "$ROOT/references/nx809j-zte-tpd/device-kernel-crc-plan-20270101.json" \
  --output "$OUT/kernel-crcs.json" > "$OUT/kernel-build.log" 2>&1
make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 \
  KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= \
  CONFIG_DEBUG_INFO_BTF_MODULES= -j1 drivers/power/supply/power_supply_core.o > "$OUT/power-build.log" 2>&1
python3 "$ROOT/tools/audit_zte_tpd_device_providers.py" --stock-dir "$STOCK_DIR" \
  --kernel-report "$OUT/kernel-crcs.json" --output "$OUT/source-crcs.json"
python3 "$ROOT/tools/audit_zte_tpd_power_crcs.py" --kernel "$KERNEL_SOURCE" --build "$OUT/kernel-out" \
  --candidate "$REFERENCE_CANDIDATE" --output "$OUT/power-crcs.json"
