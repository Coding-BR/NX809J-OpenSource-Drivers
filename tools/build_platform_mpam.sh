#!/usr/bin/env bash
# Offline build only. No signing, loading or device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set diagnostic symbol table}"
: "${STOCK:?Set original platform_mpam.ko}"
: "${PROVIDER:?Set original mpam.ko}"
: "${OUT:?Set a new output directory}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
"$TEST_PYTHON" "$ROOT/tools/verify_platform_mpam_sources.py"
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/platform_mpam/." "$OUT/module/"
"$TEST_PYTHON" "$ROOT/tools/filter_module_exports.py" --symbols "$SYMVERS" \
 --module "$STOCK" --output "$OUT/filtered.symvers"
"$TEST_PYTHON" "$ROOT/tools/prepare_module_provider_symvers.py" --symbols "$OUT/filtered.symvers" \
 --provider "$PROVIDER" --consumer "$STOCK" --output "$OUT/providers.symvers"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/soc/qcom/mpam -fdebug-prefix-map=$OUT/module=../soc-repo/drivers/soc/qcom/mpam" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
"$TEST_PYTHON" "$ROOT/tools/audit_platform_mpam.py" --stock "$STOCK" \
 --candidate "$OUT/module/platform_mpam.ko" --provider "$PROVIDER" > "$OUT/audit.json"
echo "Offline runtime comparison passed. Review audit.json."
