#!/usr/bin/env bash
# Local compilation only. Never accesses a device.
set -euo pipefail
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set SYMVERS to a diagnostic kernel symbol table}"
: "${OUT:?Set OUT to a new directory without spaces}"
ROOT=$(cd "$(dirname "$0")/.." && pwd)
[[ ! -e "$OUT" && "$OUT" != *" "* ]] || { echo "Invalid OUT" >&2; exit 1; }
mkdir -p "$OUT/tree/variants/protected" "$OUT/tree/drivers/zte_misc"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT"/variants/protected/{zte_misc,zte_charger_policy} "$OUT/tree/variants/protected/"
cp "$ROOT/drivers/zte_misc/zte_misc.h" "$OUT/tree/drivers/zte_misc/"
python3 - "$SYMVERS" "${EXTRA_SYMVERS:-}" "$OUT/base.symvers" <<'PY'
import sys
from pathlib import Path
excluded = {"zte_misc_register_callback", "zte_misc_get_node_val",
            "zte_poweroff_charging_status", "zte_misc_register_owned",
            "zte_misc_unregister_owned"}
entries = {}
for filename in sys.argv[1:3]:
    if not filename:
        continue
    for line in Path(filename).read_text().splitlines():
        fields = line.split()
        if len(fields) < 4:
            raise SystemExit("Invalid symvers line")
        if fields[1] not in excluded:
            entries.setdefault(fields[1], line)
Path(sys.argv[3]).write_text("\n".join(entries.values()) + "\n")
PY
MISC="$OUT/tree/variants/protected/zte_misc"
POLICY="$OUT/tree/variants/protected/zte_charger_policy"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" M="$MISC" ARCH=arm64 LLVM=1 \
  KBUILD_SYMTYPES=1 KBUILD_EXTRA_SYMBOLS="$OUT/base.symvers" modules
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" M="$POLICY" ARCH=arm64 LLVM=1 \
  KBUILD_SYMTYPES=1 KBUILD_EXTRA_SYMBOLS="$OUT/base.symvers $MISC/Module.symvers" modules
if [[ -n "${STOCK:-}" ]]; then
  python3 "$ROOT/tools/compare_zte_misc_exports.py" --stock "$STOCK" \
    --candidate "$MISC/zte_misc.ko" > "$OUT/legacy-exports.json"
  python3 - "$OUT/legacy-exports.json" <<'PY'
import json, sys
r = json.load(open(sys.argv[1]))
if not all(v["matches"] for v in r.values()):
    raise SystemExit("Legacy export CRC mismatch")
PY
fi
