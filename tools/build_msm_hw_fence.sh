#!/usr/bin/env bash
# Build an exploratory candidate and compare it locally. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${PROVIDER_DIR:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
echo "88c8ad486fdfb6558cfe349f7608977496b8112c083a50edb352d0a8500b34cc  $STOCK" | sha256sum --check --status
case "$OUT" in *" "*|*"("*|*")"*) echo "Use an output path without spaces or parentheses" >&2; exit 1;; esac
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/msm-hw-fence" "$OUT/module"
"$TEST_PYTHON" "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" --exclude "$STOCK" \
  --provider "rproc_qcom_common=$PROVIDER_DIR/rproc_qcom_common.ko" \
  --inferred gh_dbl_rx_register=gh_dbl --inferred gh_dbl_read_and_clean=gh_dbl \
  --inferred gh_rm_register_notifier=gh_rm_drv --inferred qcom_scm_assign_mem=qcom-scm
M="$OUT/module"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 M="$M" \
  KCFLAGS="-fmacro-prefix-map=$M=../vendor/qcom/opensource/mm-drivers/hw_fence -fdebug-prefix-map=$M=../vendor/qcom/opensource/mm-drivers/hw_fence -I$M/include -I$M/ext -include $M/ext/config/kalamammdriversconf.h -DCONFIG_QTI_ENABLE_HW_FENCE_DEFAULT=1 -DCONFIG_GH_DBL_MODULE=1 -DCONFIG_GH_RM_DRV_MODULE=1 -DCONFIG_QCOM_RPROC_COMMON_MODULE=1" \
  KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$M/msm_hw_fence.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/versions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines --named-bss > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/test_msm_hw_fence.py" | tee "$OUT/host-test.txt"
"$TEST_PYTHON" "$ROOT/tools/compare_module_metadata.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/metadata.json"
"$TEST_PYTHON" - "$OUT" <<'PYTEST'
import json
from pathlib import Path
import sys

out = Path(sys.argv[1])
versions = json.loads((out / "versions.json").read_text())
for kind in ("imports", "exports"):
    row = versions[kind]
    assert not row["stock_only"] and not row["candidate_only"] and not row["crc_differences"], kind
assert all(row["match"] for row in json.loads((out / "metadata.json").read_text())["metadata"].values())
assert json.loads((out / "runtime.json").read_text())["object_normalized_match"]
PYTEST
echo "Offline build complete. No device access was performed."
