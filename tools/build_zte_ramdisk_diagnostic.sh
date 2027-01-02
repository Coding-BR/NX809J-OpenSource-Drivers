#!/usr/bin/env bash
# Build offline and retain diagnostics even when the strict candidate gate rejects it.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${OUT:?}" "${VENDOR_BOOT:?}" "${TEST_PYTHON:?}" "${EMULATION_PYTHON:?}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
set +e
OUT="$OUT/build" bash "$ROOT/tools/build_boot_candidate.sh" zte_ramdisk_reboot > "$OUT/gate.log" 2>&1
gate=$?
set -e
if ((gate)) && ! grep -qE '^Version mismatch: --show-exports$|^Normalized runtime sections differ$|^Function bytes differ:|^Metadata mismatch: vermagic$' "$OUT/gate.log"; then
  cat "$OUT/gate.log" >&2
  exit "$gate"
fi
"$TEST_PYTHON" "$ROOT/tools/report_zte_ramdisk_diagnostic.py" \
  --stock "$VENDOR_BOOT/zte_ramdisk_reboot.ko" --build "$OUT/build" --output "$OUT/diagnostic.json"
"$EMULATION_PYTHON" "$ROOT/tools/test_zte_ramdisk_reboot_emulation.py" \
  --stock "$VENDOR_BOOT/zte_ramdisk_reboot.ko" \
  --candidate "$OUT/build/module/zte_ramdisk_reboot.ko" --output "$OUT/emulation.json" > "$OUT/emulation.log"
echo "Strict gate exit: $gate. Reports: $OUT"
