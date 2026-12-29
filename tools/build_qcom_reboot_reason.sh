#!/usr/bin/env bash
# Build and compare the Qualcomm reboot reason module locally.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${VENDOR_BOOT:?}" "${BOOT_MANIFEST:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
mkdir -p "$OUT/module/drivers/power/reset"
"$TEST_PYTHON" "$ROOT/tools/prepare_qcom_reboot_reason_source.py" --root "$ROOT" \
 --manifest "$ROOT/references/nx809j-qcom-reboot-reason/sources.json" \
 --stock "$VENDOR_BOOT/qcom-reboot-reason.ko" --table "$ROOT/validation/qcom-reboot-reason-stock-table.json" \
 --output "$OUT/module/drivers/power/reset/qcom-reboot-reason.c"
cp "$ROOT/drivers/qcom-reboot-reason/Makefile" "$OUT/module/Makefile"
cp -a --reflink=auto "$KERNEL_OUT" "$OUT/kernel-out"
make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= -j4 \
 drivers/nvmem/core.o kernel/reboot.o > "$OUT/build.log" 2>&1
STOCK="$VENDOR_BOOT/qcom-reboot-reason.ko"
python3 "$ROOT/tools/prepare_qcom_reboot_reason_symvers.py" --stock "$STOCK" --boot-manifest "$BOOT_MANIFEST" \
 --kernel-source "$KERNEL_SOURCE" --kernel-out "$OUT/kernel-out" \
 --kernel-providers "$ROOT/references/nx809j-qcom-reboot-reason/kernel-providers.json" \
 --source-report "$ROOT/validation/kernel-provider-batch-abis.json" \
 --source-report "$ROOT/validation/smmu-generic-kernel-provider-abis.json" \
 --source-report "$ROOT/validation/ipc-kernel-provider-abis.json" \
 --symvers "$OUT/providers.symvers" --output "$OUT/providers.json"
make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo" KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" \
 -j1 modules >> "$OUT/build.log" 2>&1
CANDIDATE="$OUT/module/qcom-reboot-reason.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
python3 "$ROOT/tools/report_qcom_reboot_reason_candidate.py" --stock "$STOCK" --candidate "$CANDIDATE" \
 --runtime "$OUT/runtime.json" --functions "$OUT/functions.json" --providers "$OUT/providers.json" --output "$OUT/report.json"
