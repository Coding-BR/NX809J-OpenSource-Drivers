#!/usr/bin/env bash
# Build and compare the Q6V5 PAS candidate locally. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${PROVIDERS:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
case "$OUT" in *" "*|*"("*|*")"*) echo "Use an output path without spaces or parentheses" >&2; exit 1;; esac
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/q6v5-pas-reconstructed" "$OUT/module"
M="$OUT/module"
args=()
for name in qcom_q6v5 rproc_qcom_common qcom_sysmon qcom_ramdump qcom_pil_info; do
  args+=(--provider "$name=$PROVIDERS/$name.ko")
done
for sym in qcom_scm_is_available qcom_scm_pas_metadata_release qcom_scm_assign_mem qcom_scm_pas_auth_and_reset qcom_scm_pas_shutdown; do
  args+=(--inferred "$sym=qcom-scm")
done
for sym in qcom_mdt_pas_init qcom_mdt_load_no_init; do
  args+=(--inferred "$sym=mdt_loader")
done
for sym in qcom_smem_state_update_bits qcom_smem_bust_hwspin_lock_by_host; do
  args+=(--inferred "$sym=smem")
done
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" --exclude "$STOCK" "${args[@]}"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 M="$M" \
 KCFLAGS="-fmacro-prefix-map=$M=../soc-repo/drivers/remoteproc -I$M -I$M/include -I$ROOT/drivers/qcom_ramdump/include -I$ROOT/drivers/dmesg_dumper/include -I$KERNEL_SOURCE -DCONFIG_QCOM_MDT_LOADER=1 -DCONFIG_QCOM_SYSMON=1 -DCONFIG_QCOM_RAMDUMP=1 -DCONFIG_QCOM_RPROC_COMMON=1 -Wno-error=macro-redefined" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$M/qcom_q6v5_pas.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines --named-bss > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/versions.json"
"$TEST_PYTHON" "$ROOT/tools/test_q6v5_pas.py" | tee "$OUT/host-test.txt"
echo "Built locally. Three provider modules are inferred and require review."
