#!/usr/bin/env bash
# Host-only tests with modeled I2C, GPIO and ZLOG.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT=$(mktemp -d)
trap 'rm -rf "$OUT"' EXIT
python3 - "$ROOT" <<'PY'
from pathlib import Path
import re
import sys
root = Path(sys.argv[1])
provider = (root / "variants/abi-rebuilt/zlog_common/zlog_common.h").read_text()
client = (root / "variants/abi-rebuilt/zte_led/zlog_client_api.h").read_text()
pattern = r"struct zlog_mod_info\s*\{[^}]*\};"
normalize = lambda text: " ".join(text.split())
assert normalize(re.search(pattern, provider).group()) == normalize(re.search(pattern, client).group())
for declaration in (
    "void zlog_client_notify(struct zlog_client *client, int error_no);",
    "int zlog_client_record(struct zlog_client *client, const char *fmt, ...);",
    "struct zlog_client *zlog_register_client(struct zlog_mod_info *mod_info);",
    "void zlog_unregister_client(struct zlog_client *client);",
):
    assert declaration in provider and declaration in client, declaration
PY
mkdir -p "$OUT/tests"
cp "$ROOT/variants/abi-rebuilt/zte_led/"{zte_led.c,zlog_client_api.h} "$OUT/"
cp "$ROOT/drivers/zte_led/tests/host_test.c" "$OUT/tests/"
CC=${CC:-gcc}
FLAGS=(-std=gnu11 -DZTE_LED_REBUILT_ZLOG_API -I "$ROOT/drivers/zte_led" -pthread)
"$CC" "${FLAGS[@]}" -O2 "$OUT/tests/host_test.c" -o "$OUT/policy"
"$OUT/policy"
if [[ ${SANITIZE:-1} == 1 ]]; then
  "$CC" "${FLAGS[@]}" -O1 -g -DZTE_LED_THREADED_TEST \
    -fsanitize=address,undefined -fno-omit-frame-pointer "$OUT/tests/host_test.c" -o "$OUT/threaded"
  UBSAN_OPTIONS=halt_on_error=1 "$OUT/threaded"
fi
