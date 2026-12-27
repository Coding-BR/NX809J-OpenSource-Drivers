#!/usr/bin/env bash
# Offline builds only. No signing, loading or device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
MODULE=${1:?Pass coresight-tgu or qcom-spmi-temp-alarm}
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set diagnostic symbol table}"
: "${STOCK:?Set original module}"
: "${OUT:?Set a new output directory}"
: "${TEST_PYTHON:=python3}"
case "$MODULE" in
 coresight-tpda) DIR=coresight_tpda; : "${PROVIDER:?Set original coresight.ko}" ;;
 coresight-tgu) DIR=coresight_tgu; : "${PROVIDER:?Set original coresight.ko}" ;;
 qcom-spmi-temp-alarm) DIR=qcom_spmi_temp_alarm ;;
 bcl_soc) DIR=bcl_soc ;;
 *) echo "Unknown module" >&2; exit 1 ;;
esac
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
"$TEST_PYTHON" "$ROOT/tools/verify_core_thermal_sources.py" --module "$MODULE" --kernel "$KERNEL_SOURCE"
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/$DIR/." "$OUT/module/"
PROVIDER_ARGS=()
if [[ "$MODULE" == coresight-* ]]; then
 "$TEST_PYTHON" "$ROOT/tools/prepare_module_provider_symvers.py" --symbols "$SYMVERS" \
  --provider "$PROVIDER" --consumer "$STOCK" --output "$OUT/providers.symvers"
 PROVIDER_ARGS=(--provider "$PROVIDER")
else
 cp "$SYMVERS" "$OUT/providers.symvers"
fi
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers -fdebug-prefix-map=$OUT/module=../soc-repo/drivers" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
"$TEST_PYTHON" "$ROOT/tools/audit_core_thermal_candidate.py" --module "$MODULE" --stock "$STOCK" \
 --candidate "$OUT/module/$MODULE.ko" "${PROVIDER_ARGS[@]}" > "$OUT/audit.json"
echo "Offline comparison passed. Review audit.json."
