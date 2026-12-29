#!/usr/bin/env bash
# Host-only tests for the rebuilt protected policy.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT=$(mktemp -d)
trap 'rm -rf "$OUT"' EXIT
BASE="$ROOT/variants/protected/zte_charger_policy"
mkdir -p "$OUT/tests"
cp "$ROOT/variants/protected-rebuilt/zte_charger_policy/zte_charger_policy.c" "$OUT/"
cp "$BASE/tests/"{host_test.c,protected_host_stubs.h} "$OUT/tests/"
CC=${CC:-gcc}
INCLUDES=(-I "$BASE/tests" -I "$BASE" -I "$ROOT/variants/protected/zte_misc")
"$CC" -std=gnu11 -O2 -Wall -Wextra -Wno-unused-parameter -Wno-sign-compare \
  -Wno-missing-field-initializers "${INCLUDES[@]}" "$OUT/tests/host_test.c" -o "$OUT/policy"
"$OUT/policy"
if [[ ${SANITIZE:-1} == 1 ]]; then
  "$CC" -std=gnu11 -O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer \
    "${INCLUDES[@]}" "$OUT/tests/host_test.c" -o "$OUT/policy-sanitized"
  UBSAN_OPTIONS=halt_on_error=1 "$OUT/policy-sanitized"
fi
