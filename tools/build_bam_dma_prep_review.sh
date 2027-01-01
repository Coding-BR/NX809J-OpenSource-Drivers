#!/usr/bin/env bash
# Build and compare BAM allocation and scatterlist preparation offline.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
export TEST_PYTHON KERNEL_SOURCE KERNEL_OUT SYMVERS STOCK
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
OUT="$OUT/builds" bash "$ROOT/tools/build_bam_dma_descriptor_review.sh" > "$OUT/builds.log" 2>&1
mkdir "$OUT/layout"
cp "$ROOT/tools/probe_bam_dma_prep_layout.c" "$OUT/layout/layout.c"
echo 'obj-m += layout.o' > "$OUT/layout/Makefile"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 M="$OUT/layout" \
 KCFLAGS="-I$OUT/builds/a/module -I$OUT/builds/a/module/include -I$KERNEL_SOURCE -DCONFIG_IPC_LOGGING=1" \
 layout.o > "$OUT/layout-build.log" 2>&1
"$TEST_PYTHON" "$ROOT/tools/test_bam_dma_prep_arm64.py" --stock "$STOCK" \
 --candidate "$OUT/builds/a/module/bam_dma.ko" --layout "$OUT/layout/layout.o" > "$OUT/prep.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_kcfi.py" --stock "$STOCK" \
 --candidate "$OUT/builds/a/module/bam_dma.ko" > "$OUT/kcfi.json"
"$TEST_PYTHON" - "$OUT/kcfi.json" <<'PYTEST'
import json, sys
report = json.load(open(sys.argv[1]))
assert report["shared_tag_count"] == report["stock_tag_count"] == report["candidate_tag_count"] == 27
assert not report["differences"] and not report["stock_only"] and not report["candidate_only"]
PYTEST
"$TEST_PYTHON" "$ROOT/tools/test_bam_dma_issue_arm64.py" --stock "$STOCK" \
 --candidate "$OUT/builds/a/module/bam_dma.ko" > "$OUT/issue.json"
