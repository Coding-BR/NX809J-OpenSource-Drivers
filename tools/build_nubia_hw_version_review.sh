#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Offline reconstruction. Never load the candidate.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT must be a new directory" >&2; exit 1; }
echo "b24e66e189267f240d637d826169d1bcb28abda390260a88cf52124dbbabfc6c  $STOCK" | sha256sum --check --status
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
M="$OUT/module"
cp "$ROOT/drivers/nubia_hw_version/"{Makefile,nubia_hw_version.c,nubia_hw_version_abi.h} "$M/"
"$TEST_PYTHON" "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" \
  --output "$OUT/providers.symvers" --exclude "$STOCK"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
  KBUILD_GENDWARFKSYMS_STABLE=1 M="$M" \
  KCFLAGS="-fmacro-prefix-map=$M=../soc-repo/drivers/soc/qcom -fdebug-prefix-map=$M=../soc-repo/drivers/soc/qcom" \
  KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules > "$OUT/build.log" 2>&1
C="$M/nubia_hw_version.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_nubia_hw_version_kcfi.py" --stock "$STOCK" --candidate "$C" > "$OUT/kcfi.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_metadata.py" --stock "$STOCK" --candidate "$C" > "$OUT/module-metadata.json"
"$TEST_PYTHON" - "$STOCK" "$C" > "$OUT/metadata.json" <<'PY'
import json
import sys
from elftools.elf.elffile import ELFFile

def selected_metadata(path):
    with open(path, "rb") as f:
        data = ELFFile(f).get_section_by_name(".modinfo").data()
    result = {key: [] for key in ("alias", "license", "description", "depends", "name")}
    for entry in data.split(b"\0"):
        key, sep, value = entry.partition(b"=")
        if sep and key.decode() in result:
            result[key.decode()].append(value.decode())
    return {key: sorted(values) for key, values in result.items()}

stock, candidate = map(selected_metadata, sys.argv[1:])
print(json.dumps({"stock": stock, "candidate": candidate, "match": stock == candidate}, indent=2))
if stock != candidate:
    sys.exit("Selected module metadata differs")
PY
set +e
"$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK" --candidate "$C" > "$OUT/functions.json"
rc=$?
set -e
(( rc <= 1 )) || exit "$rc"
"$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" --candidate "$C" > "$OUT/versions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$C" --codetag-lines --named-bss > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/test_nubia_hw_version_emulation.py" --stock "$STOCK" --candidate "$C" > "$OUT/emulation.json"
"$TEST_PYTHON" - "$OUT" <<'PY_CHECK'
import json
from pathlib import Path
import sys
out = Path(sys.argv[1])
def read(name):
    return json.loads((out / (name + ".json")).read_text())
for kind in ("imports", "exports"):
    row = read("versions")[kind]
    assert not row["stock_only"] and not row["candidate_only"] and not row["crc_differences"], kind
assert read("kcfi")["match"]
assert read("emulation")["differing_cases"] == 0
PY_CHECK
echo "Offline reports in $OUT. Candidate remains unapproved for loading."
