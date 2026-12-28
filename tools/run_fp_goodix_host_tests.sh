#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
for run in a b; do
    "${HOST_CC:-clang}" -std=gnu11 -O2 -Wall -Wextra -Werror -Wno-unused-parameter \
        "$ROOT/drivers/fp_goodix/tests/host_test.c" -o "$TMP/$run"
    "$TMP/$run"
done
cmp "$TMP/a" "$TMP/b"
sha256sum "$TMP/a" | cut -d' ' -f1
