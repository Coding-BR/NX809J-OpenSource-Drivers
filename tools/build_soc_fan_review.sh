#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Offline build only. Never load or install this candidate.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
[[ ! -e "$OUT" ]] || { echo "OUT must be a new directory" >&2; exit 1; }
echo "4da6fb10051f99abf84552f6f0dd7ef2dc21f331871ec9988ce2e922e0012793  $STOCK" | sha256sum --check --status
mkdir -p "$OUT/module"
OUT=$(cd "$OUT" && pwd)
M="$OUT/module"
cp "$ROOT/drivers/soc_fan/"{Makefile,soc_fan.c} "$M/"
"$TEST_PYTHON" "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" \
  --output "$OUT/providers.symvers" --exclude "$STOCK"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
  KBUILD_GENDWARFKSYMS_STABLE=1 M="$M" \
  KCFLAGS="-fmacro-prefix-map=$M=../soc-repo/drivers/soc/qcom -fdebug-prefix-map=$M=../soc-repo/drivers/soc/qcom" \
  KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules > "$OUT/build.log" 2>&1
C="$M/soc_fan.ko"
"$TEST_PYTHON" - "$STOCK" "$C" > "$OUT/metadata.json" <<'PY'
import json
import subprocess
import sys

def metadata(path):
    return {key: sorted(subprocess.check_output(["modinfo", "-F", key, path], text=True).splitlines())
            for key in ("name", "license", "description", "depends", "alias", "import_ns",
                        "softdep", "built_with", "vermagic")}

stock, candidate = map(metadata, sys.argv[1:])
match = all(stock[key] == candidate[key] for key in stock if key != "vermagic")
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
"$TEST_PYTHON" "$ROOT/tools/test_soc_fan_emulation.py" --stock "$STOCK" --candidate "$C" > "$OUT/emulation.json"
"$TEST_PYTHON" "$ROOT/tools/test_soc_fan_probe_emulation.py" --stock "$STOCK" --candidate "$C" > "$OUT/probe-emulation.json"
"$TEST_PYTHON" "$ROOT/tools/test_soc_fan_supply_ownership.py" --candidate "$C" > "$OUT/supply-ownership.json"
"$TEST_PYTHON" "$ROOT/tools/compare_soc_fan_kcfi.py" --stock "$STOCK" --candidate "$C" > "$OUT/kcfi.json"
echo "Offline reports in $OUT. Candidate remains unapproved for loading."
