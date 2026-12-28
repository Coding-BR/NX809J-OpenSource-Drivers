#!/usr/bin/env bash
# Build a partial candidate offline. Never load the resulting module.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${PROVIDERS:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
case "$OUT" in *" "*|*"("*|*")"*) echo "Use an output path without spaces or parentheses" >&2; exit 1;; esac
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/qcom-q6v5-oneplus-trial" "$OUT/module"
M="$OUT/module"
args=()
for name in qcom_sysmon zlog_common rproc_qcom_common; do
  args+=(--provider "$name=$PROVIDERS/$name.ko")
done
for sym in qmp_get qmp_put qmp_send; do args+=(--inferred "$sym=qcom_aoss"); done
for sym in qcom_smem_get qcom_smem_state_update_bits devm_qcom_smem_state_get; do
  args+=(--inferred "$sym=smem")
done
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" --exclude "$STOCK" "${args[@]}"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 M="$M" \
 KCFLAGS="-fmacro-prefix-map=$M=../soc-repo/drivers/remoteproc -fdebug-prefix-map=$M=../soc-repo/drivers/remoteproc -I$M -I$ROOT/drivers/q6v5-pas-reconstructed/include -I$KERNEL_SOURCE -I$ROOT/drivers/zlog_common -DCONFIG_QCOM_SYSMON=1 -DCONFIG_QCOM_AOSS_QMP=1 -Wno-error=macro-redefined" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
candidate="$M/qcom_q6v5.ko"
set +e
"$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK" --candidate "$candidate" > "$OUT/functions.json"
result=$?
set -e
if [ "$result" -gt 1 ]; then exit "$result"; fi
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$candidate" --codetag-lines --named-bss > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" --candidate "$candidate" > "$OUT/versions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$candidate" > "$OUT/calls.json"
"$TEST_PYTHON" "$ROOT/tools/test_qcom_q6v5_emulation.py" --stock "$STOCK" --candidate "$candidate" > "$OUT/emulation.json"
python3 "$ROOT/tools/test_qcom_q6v5_markers.py" | tee "$OUT/host-test.txt"
python3 "$ROOT/tools/test_qcom_q6v5_interrupts.py" | tee "$OUT/host-irq-test.txt"
echo "Partial trial only. Inspect all reports before further work."
