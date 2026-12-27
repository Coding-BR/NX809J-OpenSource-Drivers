#!/usr/bin/env bash
# Build and compare locally. Never loads a module or accesses the device.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE to the prepared kernel source}"
: "${KERNEL_OUT:?Set KERNEL_OUT to the prepared kernel output}"
: "${SYMVERS:?Set SYMVERS to the diagnostic symbol versions}"
: "${STOCK:?Set STOCK to the extracted stock stm_heartbeat.ko}"
: "${OUT:?Set OUT to a new output directory}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT must not exist" >&2; exit 1; }
[[ $(modinfo -F depends "$STOCK") == stm_core ]] || { echo "Unexpected stock dependency" >&2; exit 1; }
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT/drivers/stm_heartbeat/"{Makefile,stm_heartbeat.c} "$OUT/module/"
# The diagnostic symbol list labels these providers vmlinux. Restore their
# observed module owner so modpost emits the stock depends=stm_core metadata.
python3 - "$SYMVERS" "$OUT/provider-corrected.symvers" <<'PY'
import sys
from pathlib import Path
names = {"stm_source_register_device", "stm_source_unregister_device", "stm_source_write"}
lines, seen = [], set()
for line in Path(sys.argv[1]).read_text().splitlines():
    fields = line.split("\t")
    if len(fields) > 2 and fields[1] in names:
        seen.add(fields[1])
        fields[2] = "stm_core"
    lines.append("\t".join(fields))
if seen != names:
    raise SystemExit("Missing STM provider symbols")
Path(sys.argv[2]).write_text("\n".join(lines) + "\n")
PY
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
  KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT/module" \
  KBUILD_EXTRA_SYMBOLS="$OUT/provider-corrected.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/stm_heartbeat.ko"
[[ $(modinfo -F depends "$CANDIDATE") == stm_core ]] || { echo "Unexpected candidate dependency" >&2; exit 1; }
modprobe --show-modversions "$STOCK" | sort > "$OUT/stock-versions.txt"
modprobe --show-modversions "$CANDIDATE" | sort > "$OUT/candidate-versions.txt"
diff -u "$OUT/stock-versions.txt" "$OUT/candidate-versions.txt"
"$TEST_PYTHON" "$ROOT/tools/compare_stm_elf.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/elf-comparison.json"
"$TEST_PYTHON" "$ROOT/tools/test_stm_heartbeat_arm64.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/arm64.json"
cc -std=c11 -Wall -Wextra -Werror -fsanitize=undefined \
  -I"$ROOT/drivers/stm_heartbeat/tests/include" \
  "$ROOT/drivers/stm_heartbeat/tests/test_stm_heartbeat.c" -o "$OUT/host-test"
"$OUT/host-test" | tee "$OUT/host-test.txt"
echo "Local dependency, CRC, ELF, ARM64 and host checks passed."
