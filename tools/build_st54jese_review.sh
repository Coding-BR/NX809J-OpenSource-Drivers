#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Offline compilation and comparison only. Never loads or installs a module.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT must be a new directory" >&2; exit 1; }
echo "0aa21cab37aa5c45ca339945f881849dcd81c46ce6aa9d7ce9c26898ecb8c0c0  $STOCK" | sha256sum --check --status
mkdir -p "$OUT"
OUT=$(cd "$OUT" && pwd)
M="$OUT/module"
cp -a "$ROOT/drivers/st54jese" "$M"
"$TEST_PYTHON" "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" \
  --output "$OUT/providers.symvers" --exclude "$STOCK"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
  KBUILD_GENDWARFKSYMS_STABLE=1 M="$M" \
  KCFLAGS="-fmacro-prefix-map=$M=../soc-repo/drivers/nfc/st54j -fdebug-prefix-map=$M=../soc-repo/drivers/nfc/st54j" \
  KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules > "$OUT/build.log" 2>&1
C="$M/st54jese.ko"
for pair in "compare_all_function_symbols:functions" "compare_module_versions:versions" "compare_module_runtime:runtime"; do
  tool=${pair%:*}; report=${pair#*:}
  set +e
  "$TEST_PYTHON" "$ROOT/tools/$tool.py" --stock "$STOCK" --candidate "$C" > "$OUT/$report.json"
  rc=$?
  set -e
  (( rc <= 1 )) || exit "$rc"
done
"$TEST_PYTHON" "$ROOT/tools/test_st54jese_power_emulation.py" --stock "$STOCK" \
  --candidate "$C" > "$OUT/power.json"

mkdir "$OUT/layout"
cp "$ROOT/tools/probe_st54jese_spi_layout.c" "$OUT/layout/layout.c"
printf 'obj-m += layout.o\n' > "$OUT/layout/Makefile"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
  M="$OUT/layout" layout.o > "$OUT/layout-build.log" 2>&1
"$TEST_PYTHON" "$ROOT/tools/verify_st54jese_spi_layout.py" \
  "$OUT/layout/layout.o" > "$OUT/spi-layout.json"
"$TEST_PYTHON" "$ROOT/tools/test_st54jese_spi_emulation.py" --stock "$STOCK" \
  --candidate "$C" > "$OUT/spi.json"
"$TEST_PYTHON" "$ROOT/tools/test_st54jese_ioctl_emulation.py" --stock "$STOCK" \
  --candidate "$C" > "$OUT/ioctl.json"
"$TEST_PYTHON" "$ROOT/tools/test_st54jese_open_emulation.py" --stock "$STOCK" \
  --candidate "$C" > "$OUT/open.json"
"$TEST_PYTHON" "$ROOT/tools/test_st54jese_probe_emulation.py" --stock "$STOCK" \
  --candidate "$C" > "$OUT/probe.json"
"$TEST_PYTHON" "$ROOT/tools/test_st54jese_detach_emulation.py" \
  --candidate "$C" > "$OUT/detach.json"
"$TEST_PYTHON" "$ROOT/tools/test_st54jese_io_emulation.py" --stock "$STOCK" \
  --candidate "$C" > "$OUT/io.json"

"$TEST_PYTHON" - "$STOCK" "$C" > "$OUT/metadata.json" <<'PY'
import json
import subprocess
import sys

def metadata(path):
    return {key: sorted(subprocess.check_output(["modinfo", "-F", key, path], text=True).splitlines())
            for key in ("name", "license", "author", "description", "depends", "alias",
                        "parm", "built_with", "vermagic")}

stock, candidate = map(metadata, sys.argv[1:])
match = all(stock[key] == candidate[key] for key in stock if key not in ("built_with", "vermagic"))
print(json.dumps({"stock": stock, "candidate": candidate, "selected_match": match}, indent=2))
if not match:
    sys.exit("Selected metadata differs")
PY
echo "Offline reports in $OUT. Candidate remains unapproved for loading."
