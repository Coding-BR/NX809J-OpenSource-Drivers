#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Compile pinned kernel objects in a private output tree.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK:?}" "${OUT:?}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
python3 "$ROOT/tools/probe_pci_msm_kernel_crcs.py" --kernel-source "$KERNEL_SOURCE" --verify-only
cp -a --reflink=auto "$KERNEL_OUT" "$OUT/kernel-out"
mapfile -t objects < <(python3 - "$ROOT/references/nx809j-pci-msm-kernel-probe/sources.json" <<'PY'
import json, pathlib, sys
for entry in json.load(open(sys.argv[1])):
    if not entry.get("extra_cflags"):
        print(pathlib.Path(entry["kernel_path"]).with_suffix(".o"))
PY
)
make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= \
 CONFIG_DEBUG_INFO_BTF_MODULES= -j"${JOBS:-8}" "${objects[@]}" > "$OUT/build.log" 2>&1
while IFS=$'\t' read -r object flags; do
 make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 \
  KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= \
  CONFIG_DEBUG_INFO_BTF_MODULES= KCFLAGS="$flags" "$object" >> "$OUT/build.log" 2>&1
done < <(python3 - "$ROOT/references/nx809j-pci-msm-kernel-probe/sources.json" <<'PY'
import json, pathlib, sys
for entry in json.load(open(sys.argv[1])):
    if entry.get("extra_cflags"):
        print(str(pathlib.Path(entry["kernel_path"]).with_suffix(".o")) + "\t" +
              " ".join(entry["extra_cflags"]))
PY
)
python3 "$ROOT/tools/probe_pci_msm_kernel_crcs.py" --kernel-source "$KERNEL_SOURCE" \
 --kernel-out "$OUT/kernel-out" --stock "$STOCK" --output "$OUT/source-abis.json"
