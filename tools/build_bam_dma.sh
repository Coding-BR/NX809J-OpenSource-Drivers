#!/usr/bin/env bash
# Build and compare BAM DMA locally. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
echo "fc2214030a88f0920281e6bf6b79721e5407f5379c7ea51c8def941a2c1601e2  $STOCK" | sha256sum --check --status
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/bam_dma" "$OUT/module"
pm_args=()
case "${BAM_PM_MODE:-stock}" in
 stock) ;;
 balanced)
  python3 - "$OUT/module/bam_dma.c" <<'PY'
import hashlib, pathlib, sys
p = pathlib.Path(sys.argv[1])
data = p.read_bytes()
assert hashlib.sha256(data).hexdigest() == "5521b42718df679a177b4294bdc0eb0bbee79862f0d9bb03d456e4ae91715ffd"
assert data.count(b"pm_runtime_get_sync(bdev->dev)") == 5
data = data.replace(b"pm_runtime_get_sync(bdev->dev)", b"pm_runtime_resume_and_get(bdev->dev)")
assert hashlib.sha256(data).hexdigest() == "9c83bd80bad4b26b2c6d356a9b84f3e6a2fe1bcc571a48b5d5cd99e06211bbe6"
p.write_bytes(data)
PY
  pm_args=(--balanced-pm)
  ;;
 *) echo "BAM_PM_MODE must be stock or balanced" >&2; exit 1 ;;
esac
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" \
 --exclude "$STOCK" --observed-logging-evidence "$ROOT/validation/qcom-ipc-logging-live-ownership.json" \
 --source-verified "$ROOT/validation/bam-dma-source-crc-abis.json"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo/drivers/dma/qcom -fdebug-prefix-map=$OUT/module=../soc-repo/drivers/dma/qcom -I$OUT/module -I$OUT/module/include -I$KERNEL_SOURCE -DCONFIG_IPC_LOGGING=1" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/bam_dma.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines --named-bss > "$OUT/runtime.json"
set +e
"$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
rc=$?
set -e
(( rc <= 1 )) || exit "$rc"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/raw-functions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/versions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_metadata.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/metadata.json"
"$TEST_PYTHON" "$ROOT/tools/test_bam_dma.py" --source "$OUT/module/bam_dma.c" | tee "$OUT/host-test.txt"
mkdir "$OUT/layout"
cp "$ROOT/tools/probe_bam_dma_layout.c" "$OUT/layout/layout.c"
echo 'obj-m += layout.o' > "$OUT/layout/Makefile"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 M="$OUT/layout" \
 KCFLAGS="-I$OUT/module -I$OUT/module/include -I$KERNEL_SOURCE -DCONFIG_IPC_LOGGING=1" layout.o > "$OUT/layout-build.log" 2>&1
"$TEST_PYTHON" "$ROOT/tools/verify_bam_dma_layout.py" "$OUT/layout/layout.o" > "$OUT/layout.json"
"$TEST_PYTHON" "$ROOT/tools/test_bam_dma_arm64.py" --stock "$STOCK" --candidate "$CANDIDATE" "${pm_args[@]}" > "$OUT/arm64.json"
"$TEST_PYTHON" - "$OUT" <<'PYTEST'
import json, sys
from pathlib import Path
out = Path(sys.argv[1])
import os
if os.environ.get("BAM_PM_MODE", "stock") == "stock":
    runtime = json.loads((out / "runtime.json").read_text())
    raw = json.loads((out / "raw-functions.json").read_text())
    assert runtime["match"], runtime
    assert len(raw) == 33, len(raw)
    assert all(row["stock"] and row["candidate"] and
               row["stock"]["raw_sha256"] == row["candidate"]["raw_sha256"] and
               row["direct_external_branches_match"] and row["indirect_call_count_matches"]
               for row in raw.values()), "Function comparison failed"
versions = json.loads((out / "versions.json").read_text())
for kind in ("imports", "exports"):
    row = versions[kind]
    assert not row["stock_only"] and not row["candidate_only"] and not row["crc_differences"], kind
metadata = json.loads((out / "metadata.json").read_text())["metadata"]
assert all(row["match"] for key, row in metadata.items() if key not in ("vermagic", "built_with")), metadata
PYTEST
