#!/usr/bin/env bash
# Offline builds only. No signing, loading or device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
MODULE=${1:?Pass a module name}
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set diagnostic symbol table}"
: "${STOCK:?Set original module}"
: "${OUT:?Set a new output directory}"
: "${TEST_PYTHON:=python3}"
case "$MODULE" in
 coresight-remote-etm|coresight-tmc-sec) DIR=coresight_extended; SOURCE_DIR=drivers/hwtracing/coresight; PROVIDERS=(coresight coresight-qmi coresight-csr) ;;
 coresight-trace-noc) DIR=coresight_extended; SOURCE_DIR=drivers/hwtracing/coresight; PROVIDERS=(coresight) ;;
 mpam_msc) DIR=mpam_extended; SOURCE_DIR=drivers/soc/qcom/mpam; PROVIDERS=() ;;
 slc_mpam) DIR=mpam_extended; SOURCE_DIR=drivers/soc/qcom/mpam; PROVIDERS=(platform_mpam mpam_msc) ;;
 *) echo "Unknown module" >&2; exit 2 ;;
esac
if (( ${#PROVIDERS[@]} )); then : "${PROVIDER_DIR:?Set directory of original provider modules}"; fi
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
"$TEST_PYTHON" "$ROOT/tools/verify_extended_sources.py" --module "$MODULE"
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/$DIR/." "$OUT/module/"
cp "$SYMVERS" "$OUT/current.symvers"
if [[ "$MODULE" == mpam_msc ]]; then
 "$TEST_PYTHON" "$ROOT/tools/filter_module_exports.py" --symbols "$OUT/current.symvers" \
  --module "$STOCK" --output "$OUT/filtered.symvers"
 mv "$OUT/filtered.symvers" "$OUT/current.symvers"
fi
ARGS=()
for provider in "${PROVIDERS[@]}"; do
 "$TEST_PYTHON" "$ROOT/tools/prepare_module_provider_symvers.py" --symbols "$OUT/current.symvers" \
  --provider "$PROVIDER_DIR/$provider.ko" --consumer "$STOCK" --output "$OUT/next.symvers"
 mv "$OUT/next.symvers" "$OUT/current.symvers"
 ARGS+=(--provider "$PROVIDER_DIR/$provider.ko")
done
if [[ "$MODULE" == coresight-tmc-sec ]]; then
 "$TEST_PYTHON" "$ROOT/tools/prepare_tmc_scm_symvers.py" --symbols "$OUT/current.symvers" \
  --stock "$STOCK" --output "$OUT/next.symvers"
 mv "$OUT/next.symvers" "$OUT/current.symvers"
fi
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 MODULE="$MODULE" \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/$SOURCE_DIR -fdebug-prefix-map=$OUT/module=../soc-repo/$SOURCE_DIR" \
 KBUILD_EXTRA_SYMBOLS="$OUT/current.symvers" modules 2>&1 | tee "$OUT/build.log"
"$TEST_PYTHON" "$ROOT/tools/audit_extended_candidate.py" --module "$MODULE" --stock "$STOCK" \
 --candidate "$OUT/module/$MODULE.ko" "${ARGS[@]}" > "$OUT/audit.json"
echo "Offline comparison passed. Review audit.json."
