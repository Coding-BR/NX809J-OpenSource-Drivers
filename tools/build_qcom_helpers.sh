#!/usr/bin/env bash
# Offline builds only. No signing, loading or device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
MODULE=${1:?Pass a module name}
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set SYMVERS}"
: "${STOCK:?Set STOCK}"
: "${OUT:?Set a new OUT directory}"
: "${TEST_PYTHON:=python3}"
case "$MODULE" in
 coresight-csr) SOURCE_DIR=drivers/hwtracing/coresight; PROVIDER=coresight ;;
 cpu_mpam) SOURCE_DIR=drivers/soc/qcom/mpam; PROVIDER=mpam ;;
 dcc_v2|qcom_va_minidump) SOURCE_DIR=drivers/soc/qcom; PROVIDER=minidump ;;
 *) echo "Unknown module" >&2; exit 2 ;;
esac
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
"$TEST_PYTHON" "$ROOT/tools/verify_qcom_helpers_sources.py" --module "$MODULE"
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/offline_qcom_helpers/." "$OUT/module/"
cp "$SYMVERS" "$OUT/current.symvers"
ARGS=()
if [[ "$MODULE" == coresight-csr || "$MODULE" == qcom_va_minidump ]]; then
 "$TEST_PYTHON" "$ROOT/tools/filter_module_exports.py" --symbols "$OUT/current.symvers" --module "$STOCK" --output "$OUT/next.symvers"
 mv "$OUT/next.symvers" "$OUT/current.symvers"
fi
if [[ "$PROVIDER" == minidump ]]; then
 "$TEST_PYTHON" "$ROOT/tools/prepare_minidump_symvers.py" --symbols "$OUT/current.symvers" --stock "$STOCK" --output "$OUT/next.symvers"
else
 : "${PROVIDER_DIR:?Set original provider module directory}"
 "$TEST_PYTHON" "$ROOT/tools/prepare_module_provider_symvers.py" --symbols "$OUT/current.symvers" \
  --provider "$PROVIDER_DIR/$PROVIDER.ko" --consumer "$STOCK" --output "$OUT/next.symvers"
 ARGS+=(--provider "$PROVIDER_DIR/$PROVIDER.ko")
fi
mv "$OUT/next.symvers" "$OUT/current.symvers"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 MODULE="$MODULE" \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/$SOURCE_DIR -fdebug-prefix-map=$OUT/module=../soc-repo/$SOURCE_DIR" \
 KBUILD_EXTRA_SYMBOLS="$OUT/current.symvers" modules 2>&1 | tee "$OUT/build.log"
"$TEST_PYTHON" "$ROOT/tools/audit_qcom_helpers.py" --module "$MODULE" --stock "$STOCK" \
 --candidate "$OUT/module/$MODULE.ko" "${ARGS[@]}" > "$OUT/audit.json"
echo "Offline comparison passed. Review audit.json."
