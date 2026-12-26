#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT=$(mktemp -d)
trap 'rm -rf "$OUT"' EXIT
mkdir -p "$OUT/tests"
cp "$ROOT/variants/abi/zte_power_supply/zte_power_supply.c" "$OUT/"
cp "$ROOT/drivers/zte_power_supply/tests/"{host_stubs.h,host_test.c} "$OUT/tests/"
cp "$ROOT/variants/abi/zte_power_supply/tests/usb_descriptor_test.c" "$OUT/tests/"
"${CC:-gcc}" -std=gnu11 -O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer \
  '-DEXPORT_SYMBOL(symbol)=' -DPOWER_SUPPLY_PROP_USB_TYPE=65 \
  "$OUT/tests/usb_descriptor_test.c" -o "$OUT/test"
ASAN_OPTIONS=detect_leaks=0 "$OUT/test"
