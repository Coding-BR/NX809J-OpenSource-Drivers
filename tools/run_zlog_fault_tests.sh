#!/usr/bin/env bash
# Run the local zlog_common harness with address and undefined-behavior checks.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT=$(mktemp -d)
trap 'rm -rf "$OUT"' EXIT
"${CC:-gcc}" -std=gnu11 -O1 -g -fsanitize=address,undefined \
  -fno-omit-frame-pointer "$ROOT/drivers/zlog_common/tests/host_test.c" -o "$OUT/test"
"$OUT/test"
