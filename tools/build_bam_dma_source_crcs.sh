#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Compile pinned kernel objects for BAM DMA without accessing a device.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK:?}" "${IPC_PROVIDER:?}" "${OUT:?}"
python3 - "$ROOT" "$KERNEL_SOURCE" <<'PY'
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(sys.argv[1]) / "tools"))
from probe_bam_dma_source_crcs import entries
entries(pathlib.Path(sys.argv[2]))
PY
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
# KERNEL_OUT is a prepared, writable Kbuild output directory. Incremental builds
# update generated files there. Supply a dedicated output directory to isolate them.
mapfile -t targets < <(python3 - "$ROOT" <<'PY'
import json, pathlib, sys
root = pathlib.Path(sys.argv[1])
for entry in json.loads((root / "references/nx809j-bam-dma-source-abi/kernel-providers.json").read_text()):
    print(entry["build_target"])
PY
)
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
    KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= \
    CONFIG_DEBUG_INFO_BTF_MODULES= -j1 "${targets[@]}" > "$OUT/build.log" 2>&1
python3 "$ROOT/tools/probe_bam_dma_source_crcs.py" --kernel-source "$KERNEL_SOURCE" \
    --kernel-out "$KERNEL_OUT" --stock "$STOCK" --ipc-provider "$IPC_PROVIDER" --output "$OUT/source-abis.json"
