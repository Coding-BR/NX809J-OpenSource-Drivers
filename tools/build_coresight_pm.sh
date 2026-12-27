#!/usr/bin/env bash
# Offline build only. No signing, loading or device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set diagnostic symbol table}"
: "${STOCK_DIR:?Set local original modules directory}"
: "${OUT:?Set a new output directory}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
"$TEST_PYTHON" "$ROOT/tools/verify_coresight_pm_sources.py"
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/coresight_pm/." "$OUT/module/"
"$TEST_PYTHON" "$ROOT/tools/prepare_module_provider_symvers.py" \
 --symbols "$SYMVERS" --provider "$STOCK_DIR/coresight.ko" \
 --consumer "$STOCK_DIR/coresight-replicator.ko" --consumer "$STOCK_DIR/coresight-funnel.ko" \
 --output "$OUT/providers.symvers"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/hwtracing/coresight -fdebug-prefix-map=$OUT/module=../soc-repo/drivers/hwtracing/coresight" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
for name in coresight-replicator coresight-funnel; do
 "$TEST_PYTHON" "$ROOT/tools/audit_coresight_pm.py" --module "$name" \
 --stock "$STOCK_DIR/$name.ko" --candidate "$OUT/module/$name.ko" \
 --provider "$STOCK_DIR/coresight.ko" > "$OUT/$name-audit.json"
done
echo "Offline comparisons passed. Review the two audit reports."
