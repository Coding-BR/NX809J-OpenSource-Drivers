#!/usr/bin/env bash
# Host-only tests of the rebuilt ZLOG provider.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT=$(mktemp -d)
trap 'rm -rf "$OUT"' EXIT
CC=${CC:-gcc}
BASE="$ROOT/variants/abi-rebuilt/zlog_common/tests"
INCLUDE="$ROOT/drivers/zlog_common/tests"
"$CC" -std=gnu11 -O2 -Wall -Wextra -Wno-unused-parameter -Wno-sign-compare \
  -I "$INCLUDE" "$BASE/host_test.c" -o "$OUT/host"
"$CC" -std=gnu11 -O2 -pthread -I "$INCLUDE" "$BASE/thread_test.c" -o "$OUT/thread"
"$OUT/host"
"$OUT/thread"
if [[ ${SANITIZE:-1} == 1 ]]; then
  "$CC" -std=gnu11 -O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer \
    -I "$INCLUDE" "$BASE/host_test.c" -o "$OUT/host-sanitized"
  "$CC" -std=gnu11 -O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer -pthread \
    -I "$INCLUDE" "$BASE/thread_test.c" -o "$OUT/thread-sanitized"
  UBSAN_OPTIONS=halt_on_error=1 "$OUT/host-sanitized"
  UBSAN_OPTIONS=halt_on_error=1 "$OUT/thread-sanitized"
fi
