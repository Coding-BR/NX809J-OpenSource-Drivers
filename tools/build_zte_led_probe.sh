#!/usr/bin/env bash
# Build locally. Does not access or modify a device.
set -euo pipefail
: "${ANDROID_CC:?Set ANDROID_CC to the ARM64 Android clang executable}"
: "${OUT:?Set OUT to a new local output file}"
ROOT=$(cd "$(dirname "$0")/.." && pwd)
[[ ! -e "$OUT" ]] || { echo "OUT already exists" >&2; exit 1; }
BUILD_ID=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["candidate"]["build_id"])' \
  "${RECORD:-$ROOT/validation/zte-led-wake-fix.json}")
[[ "$BUILD_ID" =~ ^[0-9a-f]{40}$ ]] || { echo "Invalid build ID" >&2; exit 1; }
"$ANDROID_CC" -std=gnu11 -Wall -Wextra -Werror -O2 \
  "-DEXPECTED_BUILD_ID=\"$BUILD_ID\"" "$ROOT/tests/device/zte_led_probe.c" -o "$OUT"
