#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Rebuild selected kernel objects in new host directories. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK_MODULES:?}" "${OUT:?}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
export KERNEL_SOURCE KERNEL_OUT STOCK_MODULES
export STOCK="$STOCK_MODULES/pci-msm-drv.ko"
OUT="$OUT/pci" bash "$ROOT/tools/build_pci_msm_kernel_crcs.sh"
OUT="$OUT/generic" bash "$ROOT/tools/build_kernel_provider_batch.sh"

# Build the remaining assembly-related targets serially. Parallel recursive
# Kbuild jobs for arch/arm64/lib can race on dependency files.
python3 - "$ROOT" "$KERNEL_SOURCE" > "$OUT/extra-objects.txt" <<'PY'
import hashlib
import json
from pathlib import Path
import sys

root, kernel = map(Path, sys.argv[1:])
audit = json.loads((root / "validation/pci-msm-drv-source-crc-audit.json").read_text())
for row in audit["matched"].values():
    if "smmu-generic-kernel" not in row["report"] and "ipc-kernel-provider" not in row["report"]:
        continue
    source = Path(row["source"])
    if hashlib.sha256((kernel / source).read_bytes()).hexdigest() != row["source_sha256"]:
        raise SystemExit("Source hash mismatch: " + str(source))
    print(source.with_suffix(".o"))
PY
while read -r object; do
  make -C "$KERNEL_SOURCE" O="$OUT/generic/kernel-out" ARCH=arm64 LLVM=1 \
    KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= \
    CONFIG_DEBUG_INFO_BTF_MODULES= -j1 "$object" >> "$OUT/extra-build.log" 2>&1
done < "$OUT/extra-objects.txt"
python3 "$ROOT/tools/audit_pci_device_config_crcs.py" \
  --kernel-source "$KERNEL_SOURCE" --pci-out "$OUT/pci/kernel-out" \
  --generic-out "$OUT/generic/kernel-out" --stock "$STOCK" --output "$OUT/report.json"
