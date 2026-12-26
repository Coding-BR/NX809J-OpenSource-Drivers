#!/usr/bin/env bash
# Host-only tests. The SRCU and workqueue implementations are test models.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT=$(mktemp -d)
trap 'rm -rf "$OUT"' EXIT
CC=${CC:-gcc}
REGISTRY="$ROOT/variants/protected/zte_misc/tests/registry_test.c"
POLICY="$ROOT/variants/protected/zte_charger_policy/tests/host_test.c"
"$CC" -std=gnu11 -O2 -Wall -Wextra -Werror -Wno-unused-parameter -pthread \
  "$REGISTRY" -o "$OUT/registry"
"$CC" -std=gnu11 -O2 -Wall -Wextra -Wno-unused-parameter -Wno-sign-compare \
  -Wno-missing-field-initializers "$POLICY" -o "$OUT/policy"
"$OUT/registry"
"$OUT/policy"
if [[ ${SANITIZE:-1} == 1 ]]; then
  "$CC" -std=gnu11 -O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer \
    -pthread "$REGISTRY" -o "$OUT/registry-sanitized"
  "$CC" -std=gnu11 -O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer \
    "$POLICY" -o "$OUT/policy-sanitized"
  UBSAN_OPTIONS=halt_on_error=1 "$OUT/registry-sanitized"
  UBSAN_OPTIONS=halt_on_error=1 "$OUT/policy-sanitized"
fi
