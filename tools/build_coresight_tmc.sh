#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Offline build and comparison only. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
: "${PROVIDERS:=$(dirname "$STOCK")}" "${TEST_PYTHON:=python3}"
echo "8848750f0886eed29112d3858dec31ab7b51ec0efd79a4b8f22741e0002a3257  $STOCK" | sha256sum --check --status
"$TEST_PYTHON" - "$ROOT" <<'PY'
import hashlib, json, sys
from pathlib import Path
root = Path(sys.argv[1])
for entry in json.loads((root / "references/nx809j-coresight-tmc/sources.json").read_text()):
    path = root / entry["file"]
    assert hashlib.sha256(path.read_bytes()).hexdigest() == entry["local_sha256"], path
PY
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/coresight_tmc" "$OUT/module"
"$TEST_PYTHON" "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" \
  --exclude "$STOCK" --provider "coresight=$PROVIDERS/coresight.ko" \
  --provider "coresight-csr=$PROVIDERS/coresight-csr.ko" \
  --provider "usb_f_qdss=$PROVIDERS/usb_f_qdss.ko" \
  --inferred qcom_iommu_get_mappings_configuration=qcom_iommu_util
FLAGS="-include $OUT/module/include/linux/coresight.h -fmacro-prefix-map=$OUT/module=../soc-repo/drivers/hwtracing/coresight -fdebug-prefix-map=$OUT/module=../soc-repo/drivers/hwtracing/coresight -I$OUT/module/include -DCONFIG_CORESIGHT=1 -DCONFIG_CORESIGHT_CSR=1 -DCONFIG_USB_F_QDSS=1 -DCONFIG_CORESIGHT_LINK_AND_SINK_TMC=1"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
  M="$OUT/module" KCFLAGS="$FLAGS" KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/coresight-tmc.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_coresight_tmc_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/versions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_metadata.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/metadata.json"
mkdir "$OUT/layout"
cp "$ROOT/tools/probe_coresight_tmc_layout.c" "$OUT/layout/layout.c"
echo 'obj-m += layout.o' > "$OUT/layout/Makefile"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 M="$OUT/layout" \
  KCFLAGS="-include $OUT/module/include/linux/coresight.h -I$OUT/module -I$OUT/module/include -DCONFIG_CORESIGHT=1 -DCONFIG_CORESIGHT_CSR=1 -DCONFIG_USB_F_QDSS=1 -DCONFIG_CORESIGHT_LINK_AND_SINK_TMC=1" layout.o > "$OUT/layout-build.log" 2>&1
"$TEST_PYTHON" "$ROOT/tools/check_coresight_tmc_layout.py" "$OUT/layout/layout.o" > "$OUT/layout.json"
"$TEST_PYTHON" - "$OUT" <<'PY'
import json, sys
from pathlib import Path
out = Path(sys.argv[1])
v = json.loads((out / "versions.json").read_text())
for kind in ("imports", "exports"):
    row = v[kind]
    assert not row["stock_only"] and not row["candidate_only"] and not row["crc_differences"], kind
m = json.loads((out / "metadata.json").read_text())["metadata"]
for key, row in m.items():
    if key == "depends":
        assert sorted(row["stock"][0].split(",")) == sorted(row["candidate"][0].split(","))
    else:
        assert row["match"], key
print("Offline runtime, versions, metadata and layout checks passed.")
PY
