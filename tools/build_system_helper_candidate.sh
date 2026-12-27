#!/usr/bin/env bash
# Offline builds only. No signing, loading or device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
MODULE=${1:?Pass hung_task_enh or qcom_ramdump}
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set diagnostic symbol table}"
: "${STOCK:?Set original module}"
: "${OUT:?Set a new output directory}"
: "${TEST_PYTHON:=python3}"
case "$MODULE" in hung_task_enh|qcom_ramdump) ;; *) exit 2 ;; esac
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
"$TEST_PYTHON" "$ROOT/tools/verify_system_helper_sources.py" --module "$MODULE" --kernel "$KERNEL_SOURCE"
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/$MODULE/." "$OUT/module/"
if [[ "$MODULE" == qcom_ramdump ]]; then
 "$TEST_PYTHON" "$ROOT/tools/filter_module_exports.py" --symbols "$SYMVERS" \
  --module "$STOCK" --output "$OUT/providers.symvers"
else
 cp "$SYMVERS" "$OUT/providers.symvers"
fi
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/soc/qcom -fdebug-prefix-map=$OUT/module=../soc-repo/drivers/soc/qcom" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
"$TEST_PYTHON" "$ROOT/tools/audit_system_helper_candidate.py" --module "$MODULE" --stock "$STOCK" \
 --candidate "$OUT/module/$MODULE.ko" > "$OUT/audit.json"
echo "Offline comparison passed. Review audit.json."
