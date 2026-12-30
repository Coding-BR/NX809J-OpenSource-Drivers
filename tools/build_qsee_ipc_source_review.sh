#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Compile and compare the QSEE IPC bridge offline. Never load the result.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
case "$OUT" in *" "*|*"("*|*")"*) echo "Use a simple output path" >&2; exit 1;; esac
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
python3 - "$ROOT" <<'PY'
import hashlib, json, pathlib, sys
root = pathlib.Path(sys.argv[1])
manifest = json.loads((root / "references/nx809j-qsee-ipc-irq-bridge/strict-sources.json").read_text())
for entry in manifest:
    if hashlib.sha256((root / entry["path"]).read_bytes()).hexdigest() != entry["sha256"]:
        raise SystemExit("Source hash mismatch: " + entry["path"])
PY
python3 "$ROOT/tools/audit_qsee_ipc_source_crcs.py" --stock "$STOCK" \
    --output "$OUT/source-crc-audit.json" --symvers "$OUT/providers.symvers"
cmp "$OUT/source-crc-audit.json" "$ROOT/validation/qsee-ipc-irq-bridge-source-crc-audit.json"
cp -a "$ROOT/variants/oneplus-reference/qsee_ipc_irq_bridge" "$OUT/module"
M="$OUT/module"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
    M="$M" KCFLAGS="-fmacro-prefix-map=$M=../soc-repo/drivers/soc/qcom -fdebug-prefix-map=$M=../soc-repo/drivers/zte -fdebug-prefix-map=$KERNEL_OUT=../nx809j-kernel-out -DCONFIG_QCOM_RPROC_COMMON=1 -DCONFIG_IPC_LOGGING=1 -I$M -I$M/include -I$KERNEL_SOURCE" \
    KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules > "$OUT/build.log" 2>&1
candidate="$M/qsee_ipc_irq_bridge.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" --candidate "$candidate" > "$OUT/versions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$candidate" \
    --codetag-lines --named-bss > "$OUT/runtime.json"
python3 - "$OUT" <<'PY'
import json, pathlib, sys
out = pathlib.Path(sys.argv[1])
runtime = json.loads((out / "runtime.json").read_text())
versions = json.loads((out / "versions.json").read_text())
if not runtime["match"] or len(versions["imports"]["matching"]) != 37:
    raise SystemExit("Runtime or import CRC mismatch")
print("Runtime comparison and 37 import CRCs match")
PY
