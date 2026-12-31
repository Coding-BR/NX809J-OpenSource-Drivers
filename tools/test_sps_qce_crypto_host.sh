#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Host-only mock tests. Optional Android cross-build never executes the binary.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
INCLUDE="$ROOT/drivers/qcedev-mod_dlkm/include"
SOURCE="$ROOT/tools/test_sps_qce_crypto.c"
cc -std=gnu11 -Wall -Wextra -Werror -fsanitize=address,undefined -fno-omit-frame-pointer \
    -DQCE_TEST_MOCK -I"$INCLUDE" "$SOURCE" -o "$TMP/mock"
UBSAN_OPTIONS=halt_on_error=1 "$TMP/mock" --run-device
if QCE_MOCK_FAIL=1 "$TMP/mock" --run-device > /dev/null 2>&1; then exit 1; fi
if QCE_MOCK_CORRUPT=1 "$TMP/mock" --run-device > /dev/null 2>&1; then exit 1; fi
if "$TMP/mock" > /dev/null 2>&1; then exit 1; fi
if [[ -n "${ANDROID_CC:-}" ]]; then
    "$ANDROID_CC" -std=gnu11 -Wall -Wextra -Werror -I"$INCLUDE" "$SOURCE" -o "$TMP/android"
    echo 'PASS Android cross-build'
fi
echo 'PASS mock failure, corruption and argument checks'
