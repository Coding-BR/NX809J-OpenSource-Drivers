#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Offline build and comparison. Never load the output.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${PROVIDER_DIR:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
echo "de56bb5b8b1cca09f07a0d45fc44b03d7d39498fc50d9e3bd2d72f813ce6ca67  $STOCK" | sha256sum --check --status
"$TEST_PYTHON" "$ROOT/tools/verify_pci_msm_sources.py"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
"$TEST_PYTHON" "$ROOT/tools/collect_pci_msm_provider_crcs.py" --stock "$STOCK" \
    --output "$OUT/provider-source-abis.json"
cmp "$OUT/provider-source-abis.json" "$ROOT/validation/pci-msm-provider-source-abis.json"
"$TEST_PYTHON" "$ROOT/tools/verify_pci_msm_providers.py" --stock "$STOCK" \
    --provider-dir "$PROVIDER_DIR" --symvers "$SYMVERS" > "$OUT/providers.json"
"$TEST_PYTHON" "$ROOT/tools/audit_pci_msm_source_crcs.py" --stock "$STOCK" \
    --output "$OUT/source-crc-audit.json"
cp -r "$ROOT/drivers/pci-msm-drv" "$OUT/module"
inferred=(
    --inferred qcom_clk_dump=clk-qcom
    --inferred crm_dump_regs=crm-v2 --inferred crm_write_pwr_states=crm-v2
    --inferred crm_write_perf_ol=crm-v2 --inferred crm_read_curr_perf_ol=crm-v2
    --inferred crm_get_device=crm-v2
    --inferred ipc_log_string=qcom_ipc_logging
    --inferred ipc_log_context_create=qcom_ipc_logging
    --inferred ipc_log_context_destroy=qcom_ipc_logging
    --inferred msm_gpio_mpm_wake_set=pinctrl-msm
)
"$TEST_PYTHON" "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" \
    --output "$OUT/providers.symvers" --exclude "$STOCK" \
    --source-verified "$ROOT/validation/kernel-provider-batch-abis.json" \
    --source-verified "$ROOT/validation/smmu-generic-kernel-provider-abis.json" \
    --source-verified "$ROOT/validation/ipc-kernel-provider-abis.json" \
    --source-verified "$ROOT/validation/sm8850-vendor-provider-batch-abis.json" \
    --source-verified "$ROOT/validation/pci-msm-kernel-source-abis.json" \
    --source-verified "$ROOT/validation/pci-msm-provider-source-abis.json" \
    --provider "pcie-pdc=$PROVIDER_DIR/pcie-pdc.ko" \
    --provider "rproc_qcom_common=$PROVIDER_DIR/rproc_qcom_common.ko" "${inferred[@]}"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
    M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/pci/controller -fdebug-prefix-map=$OUT/module=../soc-repo/drivers/pci/controller" \
    KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
candidate="$OUT/module/pci-msm-drv.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" --candidate "$candidate" > "$OUT/versions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_icnss2_review.py" --stock "$STOCK" --candidate "$candidate" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$candidate" > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_pci_msm_runtime.py" --stock "$STOCK" --candidate "$candidate" > "$OUT/normalized-runtime.json"
"$TEST_PYTHON" "$ROOT/tools/test_pci_msm_offline.py" --stock "$STOCK" --candidate "$candidate" > "$OUT/emulation.json"
