#!/usr/bin/env bash
# Build and compare locally. This script never loads a module or accesses a device.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}" "${KERNEL_OUT:?Set KERNEL_OUT}" \
  "${SYMVERS:?Set SYMVERS to the diagnostic symbol table}" \
  "${STOCK:?Set STOCK to the original module}" "${OUT:?Set OUT to a new directory}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT/drivers/coresight-dummy/"{Makefile,*.c,*.h} "$OUT/module/"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/hwtracing/coresight -DCONFIG_CORESIGHT_MODULE=1 -DCONFIG_CORESIGHT_QMI_MODULE=1 -DCONFIG_CORESIGHT_CSR_MODULE=1" \
 KBUILD_EXTRA_SYMBOLS="$SYMVERS" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/coresight-dummy.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" \
 --codetag-lines --symbol-map "$ROOT/references/nx809j-coresight-dummy/symbol-map.json" > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/audit_coresight_dummy_trial.py" --stock "$STOCK" --candidate "$CANDIDATE" \
 --runtime-result "$OUT/runtime.json" > "$OUT/trial.json"
echo "Offline trial only. Runtime equivalence and hardware remain unverified."
