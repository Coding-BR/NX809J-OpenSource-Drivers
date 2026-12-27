#!/usr/bin/env bash
# Build and compare locally. No device access or module loading.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}" "${KERNEL_OUT:?Set KERNEL_OUT}" \
  "${SYMVERS:?Set SYMVERS}" "${STOCK:?Set STOCK}" "${OUT:?Set OUT to a new directory}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/tmecom_intf_dlkm/." "$OUT/module/"
"$TEST_PYTHON" - "$SYMVERS" "$OUT/providers.symvers" <<'PY'
from pathlib import Path
import sys
source, dest = map(Path, sys.argv[1:])
dest.write_text("".join(line for line in source.read_text().splitlines(True)
                        if line.split()[1] not in {"tmecom_process_request", "tmelog_process_request"}))
PY
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../vendor/qcom/opensource/securemsm-kernel/tmecom -fdebug-prefix-map=$OUT/module=../vendor/qcom/opensource/securemsm-kernel/tmecom" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/tmecom-intf_dlkm.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" \
 --codetag-lines --named-bss --symbol-map "$ROOT/references/nx809j-tmecom-intf/symbol-map.json" > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/test_tmecom_intf_emulation.py" --stock "$STOCK" \
 --candidate "$CANDIDATE" > "$OUT/emulation.json"
"$TEST_PYTHON" "$ROOT/tools/compare_export_classes.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/export-classes.json"
