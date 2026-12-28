#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Offline only. Never load or install the candidate.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}" "${PROVIDER_DIR:?}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT must be a new directory" >&2; exit 1; }
echo "fe598a656ef1dbbcc48c78b0f9eb94ee1e6fe05c07f4e073f3e1c6470abbc4eb  $STOCK" | sha256sum --check --status
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
M="$OUT/module"
cp "$ROOT/drivers/ftmmod/"{Makefile,ftmmod.c} "$M/"
"$TEST_PYTHON" "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" \
  --output "$OUT/providers.symvers" --exclude "$STOCK"
"$TEST_PYTHON" "$ROOT/tools/prepare_ftmmod_providers.py" \
  --providers "$PROVIDER_DIR" --symvers "$OUT/providers.symvers"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
  KBUILD_GENDWARFKSYMS_STABLE=1 M="$M" \
  KCFLAGS="-fmacro-prefix-map=$M=../soc-repo/drivers/soc/qcom -fdebug-prefix-map=$M=../soc-repo/drivers/soc/qcom" \
  KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules > "$OUT/build.log" 2>&1
C="$M/ftmmod.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_ftmmod_kcfi.py" --stock "$STOCK" --candidate "$C" > "$OUT/kcfi.json"
"$TEST_PYTHON" - "$STOCK" "$C" > "$OUT/metadata.json" <<'PY'
import json
import subprocess
import sys

def metadata(path):
    return {key: subprocess.check_output(["modinfo", "-F", key, path], text=True).strip()
            for key in ("name", "license", "description", "depends", "built_with", "vermagic")}

stock, candidate = map(metadata, sys.argv[1:])
selected = ("name", "license", "description", "depends", "built_with")
match = all(stock[key] == candidate[key] for key in selected)
print(json.dumps({"stock": stock, "candidate": candidate, "selected_match": match}, indent=2))
if not match:
    sys.exit("Selected module metadata differs")
PY
set +e
"$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK" --candidate "$C" > "$OUT/functions.json"
rc=$?
set -e
(( rc <= 1 )) || exit "$rc"
"$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" --candidate "$C" > "$OUT/versions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$C" --codetag-lines --named-bss > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/test_ftmmod_emulation.py" --stock "$STOCK" --candidate "$C" > "$OUT/emulation.json"
"$TEST_PYTHON" "$ROOT/tools/test_ftmmod_logs.py" --stock "$STOCK" --candidate "$C" > "$OUT/logs.json"
echo "Offline reports in $OUT. Candidate remains unapproved for loading."
