#!/usr/bin/env bash
# Two independent stock-matching builds and offline descriptor tests.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
export TEST_PYTHON KERNEL_SOURCE KERNEL_OUT SYMVERS STOCK
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
for build in a b; do
  OUT="$OUT/$build" BAM_PM_MODE=stock bash "$ROOT/tools/build_bam_dma.sh" > "$OUT/$build.log" 2>&1
done
cmp "$OUT/a/module/bam_dma.ko" "$OUT/b/module/bam_dma.ko"
mkdir "$OUT/layout"
cp "$ROOT/tools/probe_bam_dma_descriptor_layout.c" "$OUT/layout/layout.c"
echo 'obj-m += layout.o' > "$OUT/layout/Makefile"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 M="$OUT/layout" \
 KCFLAGS="-I$OUT/a/module -I$OUT/a/module/include -I$KERNEL_SOURCE -DCONFIG_IPC_LOGGING=1" \
 layout.o > "$OUT/layout-build.log" 2>&1
"$TEST_PYTHON" "$ROOT/tools/verify_bam_dma_descriptor_layout.py" "$OUT/layout/layout.o" > "$OUT/descriptor-layout.json"
"$TEST_PYTHON" "$ROOT/tools/test_bam_dma_descriptors_arm64.py" --stock "$STOCK" \
 --candidate "$OUT/a/module/bam_dma.ko" --layout "$OUT/layout/layout.o" > "$OUT/descriptors.json"
"$TEST_PYTHON" - "$OUT" <<'PYTEST'
import hashlib, json, sys
from pathlib import Path
out = Path(sys.argv[1])
digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
a, b = (out / name / "module/bam_dma.ko" for name in ("a", "b"))
report = {"builds": 2, "byte_identical": digest(a) == digest(b),
          "sha256_a": digest(a), "sha256_b": digest(b), "device_access": False}
assert report["byte_identical"]
(out / "reproducibility.json").write_text(json.dumps(report, indent=2) + "\n")
PYTEST
