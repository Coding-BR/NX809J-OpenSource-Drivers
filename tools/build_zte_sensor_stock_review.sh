#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Offline stock comparison. KERNEL_OUT is a writable, prepared Kbuild output.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
python3 "$ROOT/tools/probe_zte_sensor_stock_crcs.py" --kernel-source "$KERNEL_SOURCE" --stock "$STOCK"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
REF="$ROOT/references/nx809j-zte-sensor-sensitivity-stock-review"
mapfile -t targets < <(python3 - "$REF/kernel-providers.json" <<'PY'
import json, sys
from pathlib import Path
for entry in json.load(open(sys.argv[1])):
    print(Path(entry["kernel_path"]).with_suffix(".o"))
PY
)
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= -j1 "${targets[@]}" > "$OUT/kernel-build.log" 2>&1
python3 "$ROOT/tools/probe_zte_sensor_stock_crcs.py" --kernel-source "$KERNEL_SOURCE" \
 --kernel-out "$KERNEL_OUT" --stock "$STOCK" --output "$OUT/source-crcs.json"
cp -a "$ROOT/variants/nx809j-stock-review/zte_sensor_sensitivity" "$OUT/module"
M="$OUT/module"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= M="$M" \
 KCFLAGS="-fmacro-prefix-map=$M=../soc-repo/drivers/nubia/sensors_sensitivity -fdebug-prefix-map=$M=../soc-repo/drivers/zte -fdebug-prefix-map=$KERNEL_OUT=../nx809j-kernel-out -I$M -I$KERNEL_SOURCE" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules > "$OUT/module-build.log" 2>&1
CANDIDATE="$M/zte_sensor_sensitivity.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines --named-bss > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/versions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_metadata.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/metadata.json"
"$TEST_PYTHON" "$ROOT/tools/test_zte_sensor_sensitivity_emulation.py" --stock "$STOCK" --candidate "$CANDIDATE" --output "$OUT/emulation.json" > "$OUT/emulation.log"
"$TEST_PYTHON" - "$OUT" <<'PY'
import json, sys
from pathlib import Path
out = Path(sys.argv[1])
def read(name):
    return json.loads((out / (name + ".json")).read_text())
functions = read("functions")
assert len(functions) == 21
assert all(row["stock"] and row["candidate"] and
           row["stock"]["raw_sha256"] == row["candidate"]["raw_sha256"] and
           row["direct_external_branches_match"] and row["indirect_call_count_matches"]
           for row in functions.values())
assert read("runtime")["object_normalized_match"]
for row in (read("versions")["imports"], read("versions")["exports"]):
    assert not row["stock_only"] and not row["candidate_only"] and not row["crc_differences"]
assert not read("emulation")["differences"]
print("Offline stock comparison passed")
PY
