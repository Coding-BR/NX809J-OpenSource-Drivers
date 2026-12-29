#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT=$(mktemp -d)
trap 'rm -rf "$OUT"' EXIT
mkdir -p "$OUT/tests"
SOURCE_VARIANT="${SOURCE_VARIANT:-abi}"
extra_flags=()
case "$SOURCE_VARIANT" in
  abi) cp "$ROOT/variants/abi/zte_power_supply/zte_power_supply.c" "$OUT/" ;;
  u30) cp "$ROOT/variants/u30-reference/zte_power_supply/"{zte_power_supply.c,zte_power_supply_types.h} "$OUT/"
       extra_flags+=(-Ddrvdata=drv_data -DZTE_POWER_SUPPLY_U30_TEST=1) ;;
  source) cp "$ROOT/variants/u30-rebuilt/zte_power_supply/"{zte_power_supply.c,zte_power_supply_types.h} "$OUT/"
          extra_flags+=(-Ddrvdata=drv_data -DZTE_POWER_SUPPLY_U30_TEST=1 -DZTE_POWER_SUPPLY_SOURCE_TEST=1) ;;
  *) echo "SOURCE_VARIANT must be abi, u30 or source" >&2; exit 1 ;;
esac
cp "$ROOT/drivers/zte_power_supply/tests/"{host_stubs.h,host_test.c} "$OUT/tests/"
cp "$ROOT/variants/abi/zte_power_supply/tests/usb_descriptor_test.c" "$OUT/tests/"
"${CC:-gcc}" -std=gnu11 -O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer \
  '-DEXPORT_SYMBOL(symbol)=' "${extra_flags[@]}" \
  "$OUT/tests/usb_descriptor_test.c" -o "$OUT/test"
if [[ "$SOURCE_VARIANT" == source ]]; then
  ASAN_OPTIONS=detect_leaks=1 "$OUT/test"
else
  ASAN_OPTIONS=detect_leaks=0 "$OUT/test"
fi
