#!/usr/bin/env bash
# Offline sleep-state candidate and type probe. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set SYMVERS to the diagnostic symbol table}"
: "${STOCK:?Set STOCK to the original module}"
: "${OUT:?Set OUT to a new directory}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
mkdir -p "$OUT/module" "$OUT/probe"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT/drivers/smp2p_sleepstate/"{Makefile,smp2p_sleepstate.c} "$OUT/module/"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/soc/qcom" \
 KBUILD_EXTRA_SYMBOLS="$SYMVERS" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/smp2p_sleepstate.ko"
for kind in stock candidate; do
 if [[ $kind == stock ]]; then f=$STOCK; else f=$CANDIDATE; fi
 modprobe --show-modversions "$f" | sort > "$OUT/$kind-versions.txt"
done
diff -u "$OUT/"{stock,candidate}-versions.txt
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/function-comparison.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" \
 --codetag-lines --symbol-map "$ROOT/references/nx809j-smp2p-sleepstate/symbol-map.json" > "$OUT/runtime-comparison.json"
"$TEST_PYTHON" "$ROOT/tools/test_smp2p_sleepstate_emulation.py" --stock "$STOCK" \
 --candidate "$CANDIDATE" > "$OUT/notifier-emulation.json"
cp "$ROOT/references/nx809j-smp2p-sleepstate/abi-probe/"{Makefile,smem_abi_probe.c} "$OUT/probe/"
awk '$2 !~ /^(qcom_smem_alloc|qcom_smem_get|qcom_smem_state_get|qcom_smem_state_update_bits)$/' \
 "$SYMVERS" > "$OUT/probe-providers.symvers"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/probe" \
 KBUILD_EXTRA_SYMBOLS="$OUT/probe-providers.symvers" modules 2>&1 | tee "$OUT/probe-build.log"
OUT="$OUT/provider" bash "$ROOT/tools/build_smem_state_provider_probe.sh"
"$TEST_PYTHON" "$ROOT/tools/compare_smp2p_sleepstate_abi.py" --stock "$STOCK" \
 --symvers "$OUT/probe/Module.symvers" --provider-symvers "$OUT/provider/Module.symvers" > "$OUT/abi-comparison.json"
echo "Offline comparisons generated. Remote firmware ABI remains unverified."
