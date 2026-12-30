#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Offline only. Never loads or installs a module.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT must be a new directory" >&2; exit 1; }
echo "8cb89f5068195396a5db5fba1c51f2cf6056884dbb00f7ee8af5041ccd6f32b3  $STOCK" | sha256sum --check --status
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
M="$OUT/module"
cp "$ROOT/drivers/gpio_keys_nubia/"{Makefile,gpio_keys_nubia.c} "$M/"
"$TEST_PYTHON" "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" \
  --output "$OUT/providers.symvers" --exclude "$STOCK"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
  KBUILD_GENDWARFKSYMS_STABLE=1 M="$M" \
  KCFLAGS="-fmacro-prefix-map=$M=../soc-repo/drivers/vendor/common/nubia_gpio_keys -fdebug-prefix-map=$M=../soc-repo/drivers/vendor/common/nubia_gpio_keys" \
  KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules > "$OUT/build.log" 2>&1
C="$M/gpio_keys_nubia.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" --candidate "$C" > "$OUT/versions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_metadata.py" --stock "$STOCK" --candidate "$C" > "$OUT/metadata.json"
"$TEST_PYTHON" "$ROOT/tools/compare_gpio_keys_nubia_kcfi.py" --stock "$STOCK" --candidate "$C" > "$OUT/kcfi.json"
set +e
"$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK" --candidate "$C" > "$OUT/functions.json"
rc=$?
set -e
(( rc <= 1 )) || exit "$rc"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$C" --codetag-lines --named-bss > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/test_gpio_keys_nubia_emulation.py" --stock "$STOCK" --candidate "$C" > "$OUT/emulation.json"
"$TEST_PYTHON" "$ROOT/tools/test_gpio_keys_nubia_probe.py" --stock "$STOCK" --candidate "$C" > "$OUT/probe.json"
"$TEST_PYTHON" "$ROOT/tools/test_gpio_keys_nubia_pm.py" --stock "$STOCK" --candidate "$C" > "$OUT/pm.json"
"$TEST_PYTHON" "$ROOT/tools/test_gpio_keys_nubia_store.py" --stock "$STOCK" --candidate "$C" > "$OUT/sysfs.json"
"$TEST_PYTHON" "$ROOT/tools/test_gpio_keys_nubia_work.py" --stock "$STOCK" --candidate "$C" > "$OUT/work.json"
"$TEST_PYTHON" "$ROOT/tools/test_gpio_keys_nubia_platform.py" --stock "$STOCK" --candidate "$C" > "$OUT/platform.json"
"$TEST_PYTHON" - "$OUT" "$KERNEL_OUT/include/config/kernel.release" <<'PYTEST'
import json
from pathlib import Path
import sys

out = Path(sys.argv[1])
kernel_release = Path(sys.argv[2]).read_text().strip()
versions = json.loads((out / "versions.json").read_text())
for kind in ("imports", "exports"):
    row = versions[kind]
    assert not row["stock_only"] and not row["candidate_only"] and not row["crc_differences"], kind
metadata = json.loads((out / "metadata.json").read_text())["metadata"]
assert all(row["match"] for key, row in metadata.items() if key != "vermagic"), "module metadata"
magic = metadata["vermagic"]
if not magic["match"]:
    stock_release, stock_flags = magic["stock"][0].split(" ", 1)
    candidate_release, candidate_flags = magic["candidate"][0].split(" ", 1)
    assert stock_release and candidate_release == kernel_release, "kernel release"
    assert stock_flags == candidate_flags and "modversions" in candidate_flags.split(), "vermagic flags"
    print("Vermagic release differs from stock; kernel acceptance remains unverified.")
assert json.loads((out / "emulation.json").read_text())["mismatch_count"] == 0
assert json.loads((out / "probe.json").read_text())["mismatch_count"] == 0
assert json.loads((out / "pm.json").read_text())["mismatch_count"] == 0
assert json.loads((out / "sysfs.json").read_text())["mismatch_count"] == 0
assert json.loads((out / "work.json").read_text())["mismatch_count"] == 0
assert json.loads((out / "platform.json").read_text())["mismatch_count"] == 0
assert json.loads((out / "kcfi.json").read_text())["match"]
PYTEST
echo "Offline reports in $OUT. Candidate remains unapproved for loading."
