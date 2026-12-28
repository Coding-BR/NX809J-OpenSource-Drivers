#!/usr/bin/env bash
# Build the Qualcomm SPCOM candidate locally. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
echo "1256d1e68ecebe2e84593801eb4bc001103c3d70d5e1d1b214d100b25c81c5a7  $STOCK" | sha256sum --check --status
case "$OUT" in *" "*|*"("*|*")"*) echo "Use an output path without spaces or parentheses" >&2; exit 1;; esac
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/spcom-qualcomm" "$OUT/module"
"$TEST_PYTHON" "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" --exclude "$STOCK" \
 --inferred ipc_log_string=qcom_ipc_logging --inferred ipc_log_context_create=qcom_ipc_logging \
 --inferred ipc_log_context_destroy=qcom_ipc_logging
M="$OUT/module"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 M="$M" \
 KCFLAGS="-fmacro-prefix-map=$M=../vendor/qcom/opensource/spu-kernel/drivers -fdebug-prefix-map=$M=../vendor/qcom/opensource/spu-kernel/drivers -I$M/include -I$KERNEL_SOURCE -DCONFIG_IPC_LOGGING=1 -Wno-error=macro-redefined" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$M/spcom.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json" || test "$?" = 1
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines --named-bss > "$OUT/runtime.json" || test "$?" = 1
"$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/versions.json"
"$TEST_PYTHON" "$ROOT/tools/test_spcom_qualcomm_ioctl.py" | tee "$OUT/host-test.txt"
"$TEST_PYTHON" "$ROOT/tools/compare_module_metadata.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/metadata.json"
"$TEST_PYTHON" "$ROOT/tools/test_spcom_qualcomm_arm64.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/arm64.json"
"$TEST_PYTHON" - "$OUT" <<'PYTEST'
import json
from pathlib import Path
import sys

out = Path(sys.argv[1])
versions = json.loads((out / "versions.json").read_text())
for kind in ("imports", "exports"):
    row = versions[kind]
    assert not row["stock_only"] and not row["candidate_only"] and not row["crc_differences"], kind
assert all(row["match"] for row in json.loads((out / "metadata.json").read_text())["metadata"].values())
assert json.loads((out / "runtime.json").read_text())["object_normalized_match"]
assert json.loads((out / "arm64.json").read_text())["mismatches"] == 0
PYTEST
echo "Candidate built locally. No device was accessed."
