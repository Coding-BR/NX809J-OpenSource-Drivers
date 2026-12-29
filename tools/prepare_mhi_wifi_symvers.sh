#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Diagnostic CRC table from authorized local stock modules.
set -euo pipefail
if [[ $# != 2 ]]; then
    echo "Usage: $0 STOCK_MODULE_DIRECTORY NEW_OUTPUT_DIRECTORY" >&2
    exit 2
fi
root=$(cd "$(dirname "$0")/.." && pwd)
stock_dir=$(realpath "$1")
mkdir "$2"
out=$(realpath "$2")
python3 "$root/tools/imem_diagnostic_symvers.py" "$stock_dir" "$out/base.symvers"
python3 "$root/tools/prepare_module_symvers.py" \
    --input "$out/base.symvers" --output "$out/providers.symvers" \
    --exclude "$stock_dir/mhi.ko" \
    --provider "pci-msm-drv=$stock_dir/pci-msm-drv.ko" \
    --inferred ipc_log_context_create=qcom_ipc_logging \
    --inferred ipc_log_context_destroy=qcom_ipc_logging \
    --inferred ipc_log_string=qcom_ipc_logging
