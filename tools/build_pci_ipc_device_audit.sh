#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Build IPC logging source objects twice for CRC auditing only. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK_PCI:?}" "${STOCK_LOGGING:?}" "${OUT:?}"
python3 "$ROOT/tools/audit_pci_ipc_device.py" --verify-sources
python3 - "$ROOT" "$KERNEL_OUT" <<'PY'
import hashlib,json,pathlib,sys
root,kernel=map(pathlib.Path,sys.argv[1:])
expected=json.loads((root/"validation/kernel-config-device-review-20270101.json").read_text())["inputs"]["prepared"]["text_sha256"]
if hashlib.sha256((kernel/".config").read_bytes()).hexdigest()!=expected:
    raise SystemExit("Unexpected device configuration")
PY
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
for label in first second; do
  mkdir "$OUT/$label"
  cp -a --reflink=auto "$KERNEL_OUT" "$OUT/$label/kernel-out"
  cp -a "$ROOT/drivers/qcom_ipc_logging" "$OUT/$label/module"
  make -C "$KERNEL_SOURCE" O="$OUT/$label/kernel-out" ARCH=arm64 LLVM=1 \
    KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= \
    CONFIG_DEBUG_INFO_BTF_MODULES= M="$OUT/$label/module" \
    KCFLAGS="-fmacro-prefix-map=$OUT/$label/module=../soc-repo -fdebug-prefix-map=$OUT/$label/module=../soc-repo" -j1 \
    kernel/trace/ipc_logging.o kernel/trace/ipc_logging_debug.o > "$OUT/$label/build.log" 2>&1
done
python3 "$ROOT/tools/audit_pci_ipc_device.py" --first "$OUT/first" --second "$OUT/second" \
  --pci "$STOCK_PCI" --logging "$STOCK_LOGGING" --output "$OUT/report.json"
