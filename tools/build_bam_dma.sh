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
python3 "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" \
 --exclude "$STOCK" --observed-logging-evidence "$ROOT/validation/qcom-ipc-logging-live-ownership.json"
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
"$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/versions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_metadata.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/metadata.json"
"$TEST_PYTHON" "$ROOT/tools/test_bam_dma.py" | tee "$OUT/host-test.txt"
mkdir "$OUT/layout"
cp "$ROOT/tools/probe_bam_dma_layout.c" "$OUT/layout/layout.c"
echo 'obj-m += layout.o' > "$OUT/layout/Makefile"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 M="$OUT/layout" \
 KCFLAGS="-I$OUT/module -I$OUT/module/include -I$KERNEL_SOURCE -DCONFIG_IPC_LOGGING=1" layout.o > "$OUT/layout-build.log" 2>&1
"$TEST_PYTHON" "$ROOT/tools/verify_bam_dma_layout.py" "$OUT/layout/layout.o" > "$OUT/layout.json"
"$TEST_PYTHON" "$ROOT/tools/test_bam_dma_arm64.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/arm64.json"
"$TEST_PYTHON" - "$OUT" <<'PYTEST'
import json, sys
from pathlib import Path
out = Path(sys.argv[1])
versions = json.loads((out / "versions.json").read_text())
for kind in ("imports", "exports"):
    row = versions[kind]
    assert not row["stock_only"] and not row["candidate_only"] and not row["crc_differences"], kind
metadata = json.loads((out / "metadata.json").read_text())["metadata"]
assert all(row["match"] for key, row in metadata.items() if key not in ("vermagic", "built_with")), metadata
PYTEST
