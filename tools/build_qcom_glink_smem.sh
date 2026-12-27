#!/usr/bin/env bash
# Offline build only. No signing, loading or device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set diagnostic symbol table}"
: "${STOCK:?Set original qcom_glink_smem.ko}"
: "${PROVIDER:?Set original qcom_glink.ko}"
: "${OUT:?Set a new output directory}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
"$TEST_PYTHON" "$ROOT/tools/verify_qcom_glink_smem_sources.py"
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/qcom_glink_smem/." "$OUT/module/"
"$TEST_PYTHON" "$ROOT/tools/filter_module_exports.py" --symbols "$SYMVERS" --module "$STOCK" --output "$OUT/filtered.symvers"
"$TEST_PYTHON" "$ROOT/tools/prepare_module_provider_symvers.py" --symbols "$OUT/filtered.symvers" --provider "$PROVIDER" --consumer "$STOCK" --output "$OUT/verified.symvers"
"$TEST_PYTHON" "$ROOT/tools/prepare_qcom_glink_smem_symvers.py" --symbols "$OUT/verified.symvers" --stock "$STOCK" --output "$OUT/providers.symvers"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/rpmsg -fdebug-prefix-map=$OUT/module=../soc-repo/drivers/rpmsg" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
"$TEST_PYTHON" "$ROOT/tools/audit_qcom_glink_smem.py" --stock "$STOCK" \
 --candidate "$OUT/module/qcom_glink_smem.ko" --provider "$PROVIDER" > "$OUT/audit.json"
echo "Offline comparison passed. Review audit.json."
