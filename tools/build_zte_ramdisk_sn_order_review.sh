#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Compare equivalent condition orders in offline builds only.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
echo "bdece456ab7193f6f4159bbfa7e77c2175d6c7de8db982ff1c952a88bef5a782  $ROOT/references/nx809j-ramdisk-lifecycle-review/baseline/zte_ramdisk_reboot.c" | sha256sum --check --status
echo "598d5862b03a7f1fdc60318ca53fb6837716662c591991390e6f946aafb2d740  $STOCK" | sha256sum --check --status
mkdir "$OUT"
export ROOT
OUT=$(cd "$OUT" && pwd)
export OUT
"$TEST_PYTHON" - <<'PY'
import itertools
import os
from pathlib import Path
src = Path(os.environ["ROOT"]) / "references/nx809j-ramdisk-lifecycle-review/baseline"
out = Path(os.environ["OUT"])
text = (src / "zte_ramdisk_reboot.c").read_text()
old = "if (value_len < dest_len && line_len != value_offset &&\n\t\t\t    value_len < line_len)"
assert text.count(old) == 1
terms = ("value_len < dest_len", "line_len != value_offset", "value_len < line_len")
for index, order in enumerate(itertools.permutations(terms)):
    dest = out / f"order-{index}"
    dest.mkdir()
    (dest / "Makefile").write_bytes((src / "Makefile").read_bytes())
    (dest / "zte_ramdisk_reboot.c").write_text(text.replace(old, "if (" + " && ".join(order) + ")"))
PY
for index in 0 1 2 3 4 5; do
    module="$OUT/order-$index"
    make -s -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
        KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= M="$module" \
        KCFLAGS="-fmacro-prefix-map=$module=../soc-repo" KBUILD_EXTRA_SYMBOLS="$SYMVERS" \
        modules > "$module/build.log" 2>&1
    "$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" \
        --candidate "$module/zte_ramdisk_reboot.ko" > "$module/functions.json"
done
"$TEST_PYTHON" - "$OUT" <<'PY'
import json
import sys
from pathlib import Path
root = Path(sys.argv[1])
rows = []
for index in range(6):
    row = json.loads((root / f"order-{index}/functions.json").read_text())["extract_sn_info"]
    rows.append({"order": index, "raw_match": row["stock"]["raw_sha256"] == row["candidate"]["raw_sha256"],
                 "candidate_raw_sha256": row["candidate"]["raw_sha256"]})
(root / "summary.json").write_text(json.dumps(rows, indent=2) + "\n")
PY
