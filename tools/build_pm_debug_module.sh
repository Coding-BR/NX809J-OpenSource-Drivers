#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Build a local diagnostic candidate. Never signs, installs, or loads it.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK:?}" "${SYMVERS:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" && "$OUT" != *" "* ]] || { echo "Invalid OUT" >&2; exit 1; }
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT"/drivers/pm_debug/module/{Makefile,pm_debug.c} "$OUT/module/"
cp "$ROOT/drivers/pm_debug/scoped/pm_debug_scoped.c" "$OUT/module/"
smem_args=()
if [[ -n "${SMEM:-}" ]]; then smem_args=(--smem "$SMEM"); fi
"$TEST_PYTHON" "$ROOT/tools/prepare_pm_debug_symvers.py" --stock "$STOCK" "${smem_args[@]}" \
  --symbols "$SYMVERS" --output "$OUT/diagnostic.symvers"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
  M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../drivers/pm_debug -fdebug-prefix-map=$OUT/module=../drivers/pm_debug" \
  KBUILD_EXTRA_SYMBOLS="$OUT/diagnostic.symvers" modules 2>&1 | tee "$OUT/build.log"
"$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" \
  --candidate "$OUT/module/pm_debug.ko" > "$OUT/versions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_pm_debug_params.py" --stock "$STOCK" \
  --candidate "$OUT/module/pm_debug.ko" > "$OUT/params.json"
"$TEST_PYTHON" "$ROOT/tools/compare_pm_debug_kcfi.py" --stock "$STOCK" \
  --candidate "$OUT/module/pm_debug.ko" > "$OUT/kcfi.json"
"$TEST_PYTHON" "$ROOT/tools/compare_pm_debug_scoped.py" --stock "$STOCK" \
  --candidate "$OUT/module/pm_debug.ko" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_metadata.py" --stock "$STOCK" \
  --candidate "$OUT/module/pm_debug.ko" > "$OUT/metadata.json"
"$TEST_PYTHON" "$ROOT/tools/test_pm_debug_scoped.py" --stock "$STOCK" \
  --candidate "$OUT/module/pm_debug.ko" > "$OUT/emulation.json"
"$TEST_PYTHON" - "$OUT" "$KERNEL_OUT/include/config/kernel.release" <<'PY'
import json
from pathlib import Path
import sys
out = Path(sys.argv[1])
kernel_release = Path(sys.argv[2]).read_text().strip()
def read(name):
    return json.loads((out / (name + ".json")).read_text())
versions, params, kcfi = read("versions"), read("params"), read("kcfi")
for kind in ("imports", "exports"):
    row = versions[kind]
    assert not row["stock_only"] and not row["candidate_only"] and not row["crc_differences"], kind
assert not params["differences"] and not kcfi["differences"]
metadata = read("metadata")["metadata"]
assert all(row["match"] for key, row in metadata.items() if key != "vermagic"), "module metadata"
magic = metadata["vermagic"]
if not magic["match"]:
    stock_release, stock_flags = magic["stock"][0].split(" ", 1)
    candidate_release, candidate_flags = magic["candidate"][0].split(" ", 1)
    assert stock_release and candidate_release == kernel_release, "kernel release"
    assert stock_flags == candidate_flags and "modversions" in candidate_flags.split(), "vermagic flags"
    print("Vermagic release differs from stock; kernel acceptance remains unverified.")
assert len(read("functions")["candidate"]) == 37
assert read("emulation")["candidate_is_linked_module"]
PY
