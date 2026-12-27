#!/usr/bin/env bash
# Offline build only. No signing, loading or device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set diagnostic symbol table}"
: "${STOCK:?Set original qcom_cpuss_sleep_stats_v4.ko}"
: "${PROVIDER:?Set original cpuss_telemetry.ko}"
: "${OUT:?Set a new output directory}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
"$TEST_PYTHON" "$ROOT/tools/verify_qcom_cpuss_sleep_stats_v4_sources.py"
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/qcom_cpuss_sleep_stats_v4/." "$OUT/module/"
"$TEST_PYTHON" "$ROOT/tools/prepare_cpuss_telemetry_symvers.py" \
 --symbols "$SYMVERS" --provider "$PROVIDER" --output "$OUT/providers.symvers"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/soc/qcom -fdebug-prefix-map=$OUT/module=../soc-repo/drivers/soc/qcom" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
"$TEST_PYTHON" "$ROOT/tools/audit_qcom_cpuss_sleep_stats_v4.py" --stock "$STOCK" \
 --candidate "$OUT/module/qcom_cpuss_sleep_stats_v4.ko" --provider "$PROVIDER" > "$OUT/audit.json"
echo "Offline runtime comparison passed. Review audit.json."
