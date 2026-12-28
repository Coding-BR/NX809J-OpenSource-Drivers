#!/usr/bin/env bash
# Build a partial candidate and report differences locally. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${PROVIDER_DIR:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
echo "1e5b8e9e91f304236802d52a316570f6649b8f504b58558b28909d48c62d910f  $STOCK" | sha256sum --check --status
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
mkdir "$OUT/module"
cp "$ROOT/drivers/zte_reboot_ext/"{Makefile,zte_reboot_ext.c} "$OUT/module/"
"$TEST_PYTHON" "$ROOT/tools/prepare_module_symvers.py" --input "$SYMVERS" --output "$OUT/providers.symvers" \
 --exclude "$STOCK" --provider "qcom_q6v5=$PROVIDER_DIR/qcom_q6v5.ko"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT/module" KCFLAGS="-fmacro-prefix-map=$OUT/module=../vendor/qcom/opensource/zte-drivers/zte_reboot_ext -fdebug-prefix-map=$OUT/module=../vendor/qcom/opensource/zte-drivers/zte_reboot_ext" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules 2>&1 | tee "$OUT/build.log"
CANDIDATE="$OUT/module/zte_reboot_ext.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/versions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_all_function_symbols.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json" || [ "$?" = 1 ]
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines --named-bss > "$OUT/runtime.json"
cc -std=gnu11 -Wall -Wno-unused-parameter -Wno-format-truncation -fsanitize=undefined \
 -DZTE_REBOOT_EXT_HOST_TEST "$ROOT/drivers/zte_reboot_ext/tests/host_test.c" -o "$OUT/host-test"
"$OUT/host-test" | tee "$OUT/host-test.txt"
"$TEST_PYTHON" "$ROOT/tools/test_zte_reboot_ext_emulation.py" --stock "$STOCK" \
 --candidate "$CANDIDATE" > "$OUT/emulation.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_metadata.py" --stock "$STOCK" \
 --candidate "$CANDIDATE" > "$OUT/metadata.json"
"$TEST_PYTHON" - "$OUT" <<'PYTEST'
import json
from pathlib import Path
import sys

out = Path(sys.argv[1])
versions = json.loads((out / "versions.json").read_text())
for kind in ("imports", "exports"):
    row = versions[kind]
    assert not row["stock_only"] and not row["candidate_only"] and not row["crc_differences"], kind
metadata = json.loads((out / "metadata.json").read_text())
assert all(row["match"] for row in metadata["metadata"].values()), "module metadata"
assert json.loads((out / "emulation.json").read_text())["total"] >= 4441
PYTEST
