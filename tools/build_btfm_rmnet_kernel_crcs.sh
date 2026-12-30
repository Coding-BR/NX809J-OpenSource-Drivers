#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Build pinned kernel objects for offline Bluetooth and RMNET CRC checks.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK_DIR:?}" "${OUT:?}"
manifest="$ROOT/references/nx809j-btfm-rmnet-kernel-probe/sources.json"
python3 "$ROOT/tools/probe_pci_msm_kernel_crcs.py" --kernel-source "$KERNEL_SOURCE" \
    --manifest "$manifest" --verify-only
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a --reflink=auto "$KERNEL_OUT" "$OUT/kernel-out"
mapfile -t objects < <(python3 - "$manifest" <<'PY'
import json, pathlib, sys
for entry in json.load(open(sys.argv[1])):
    if not entry.get("extra_cflags"):
        print(pathlib.Path(entry["kernel_path"]).with_suffix(".o"))
PY
)
make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 \
    KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= \
    CONFIG_DEBUG_INFO_BTF_MODULES= -j"${JOBS:-8}" "${objects[@]}" > "$OUT/build.log" 2>&1
make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 \
    KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= \
    CONFIG_DEBUG_INFO_BTF_MODULES= KCFLAGS=-DCONFIG_QCOM_RPROC_COMMON=1 \
    drivers/remoteproc/qcom_common.o >> "$OUT/build.log" 2>&1
while read -r module digest; do
    python3 "$ROOT/tools/probe_pci_msm_kernel_crcs.py" --kernel-source "$KERNEL_SOURCE" \
        --kernel-out "$OUT/kernel-out" --stock "$STOCK_DIR/$module.ko" \
        --stock-sha "$digest" --manifest "$manifest" --output "$OUT/$module-kernel-abis.json"
done <<'EOF'
btfmcodec dc1b07362b8437e43c095eb102fe2be801d5fc442da5e1d855021db509756d78
rmnet_ctl a8a9abf6dfea23aa5c94705ea9e8cb14aef1a1e3b9c915f99fc4ba0e7632167c
EOF
