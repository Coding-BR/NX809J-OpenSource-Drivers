#!/usr/bin/env bash
# Compare synthetic provider CRCs to the stock imports. No device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set SYMVERS}"
: "${STOCK:?Set STOCK to original qti_amoled_ecm.ko}"
: "${OUT:?Set OUT to a new directory}"
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
mkdir -p "$OUT"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT/references/nx809j-qti-amoled-ecm/abi-probe/"* "$OUT/"
cp "${PANEL_HEADER:-$ROOT/drivers/qti_amoled_ecm/panel_event_notifier.h}" "$OUT/panel_event_notifier.h"
python3 - "$SYMVERS" "$OUT/providers.symvers" <<'PY'
import sys
from pathlib import Path
names = {"panel_event_notifier_register", "panel_event_notifier_unregister"}
lines = Path(sys.argv[1]).read_text().splitlines()
Path(sys.argv[2]).write_text("\n".join(s for s in lines if len(s.split()) < 2 or s.split()[1] not in names) + "\n")
PY
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT" KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules > "$OUT/build.log" 2>&1
python3 - "$OUT/Module.symvers" "$STOCK" <<'PY'
import json, subprocess, sys
from pathlib import Path
names = ("panel_event_notifier_register", "panel_event_notifier_unregister")
generated = {s.split()[1]: s.split()[0] for s in Path(sys.argv[1]).read_text().splitlines()}
stock = {s.split()[1]: s.split()[0] for s in subprocess.check_output(["modprobe", "--show-modversions", sys.argv[2]], text=True).splitlines()}
print(json.dumps({"symbols": {n: {"generated_crc": generated[n], "stock_import_crc": stock[n], "match": generated[n] == stock[n]} for n in names},
                  "device_access": False, "method": "Synthetic exports using public header and diagnostic Kbuild"}, indent=2, sort_keys=True))
PY
