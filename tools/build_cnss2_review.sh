#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Build and compare offline. This script never accesses or modifies a device.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${PROVIDER_DIR:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
echo "c5d0df2847437956770935f7d30c625d8c503d49e4c5c711ffb71b3a6f9542aa  $STOCK" | sha256sum --check --status
"$TEST_PYTHON" "$ROOT/tools/verify_cnss2_sources.py"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
providers=()
for name in qcom_ipc_logging qcom_ramdump memory_dump_v2 minidump smem cnss_utils cnss_prealloc cnss_plat_ipc_qmi_svc mhi pinctrl-msm cmd-db qcom_aoss wlan_firmware_service qmi_helpers pci-msm-drv; do
    providers+=(--provider "$name=$PROVIDER_DIR/$name.ko")
done
"$TEST_PYTHON" "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" \
    --output "$OUT/providers.symvers" --exclude "$STOCK" "${providers[@]}"
cp -r "$ROOT/drivers/cnss2" "$OUT/module"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
    M="$OUT/module" KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" \
    KCFLAGS="-fmacro-prefix-map=$OUT/module=../vendor/qcom/opensource/wlan/platform/cnss2 -fdebug-prefix-map=$OUT/module=../vendor/qcom/opensource/wlan/platform/cnss2" \
    modules 2>&1 | tee "$OUT/build.log"
candidate="$OUT/module/cnss2.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" --candidate "$candidate" > "$OUT/versions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_cnss2_functions.py" --stock "$STOCK" --candidate "$candidate" --report-only > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_icnss2_review.py" --stock "$STOCK" --candidate "$candidate" > "$OUT/raw-functions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_cnss2_runtime.py" --stock "$STOCK" --candidate "$candidate" > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_metadata.py" --stock "$STOCK" --candidate "$candidate" > "$OUT/metadata.json"
"$TEST_PYTHON" - "$OUT" <<'PY'
import json
from pathlib import Path
import sys
out = Path(sys.argv[1])
versions = json.loads((out / "versions.json").read_text())
for kind in ("imports", "exports"):
    row = versions[kind]
    assert not row["stock_only"] and not row["candidate_only"] and not row["crc_differences"], kind
functions = json.loads((out / "functions.json").read_text())
assert not functions["stock_only"] and not functions["candidate_only"]
metadata = json.loads((out / "metadata.json").read_text())
depends = metadata["metadata"]["depends"]
depends["match"] = (sorted(",".join(depends["stock"]).split(",")) ==
                    sorted(",".join(depends["candidate"]).split(",")))
depends["comparison"] = "dependency names compared without order"
(out / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n")
assert all(row["match"] for row in metadata["metadata"].values())
runtime = json.loads((out / "runtime.json").read_text())
assert runtime["match"], "runtime comparison"
print("CNSS2 normalized runtime and ABI comparisons passed.")
PY
