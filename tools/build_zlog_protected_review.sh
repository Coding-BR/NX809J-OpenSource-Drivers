#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Build two independent NX809J candidates locally. Never accesses the phone.
set -euo pipefail
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${BASE_SYMVERS:?}" "${OUT:?}" "${INSTALLED_ZTE_MISC:?}"
ROOT=$(cd "$(dirname "$0")/.." && pwd)
[[ ! -e "$OUT" && "$OUT" != *" "* ]] || { echo 'OUT must be new without spaces' >&2; exit 1; }
mkdir -p "$OUT"
OUT=$(cd "$OUT" && pwd)
python3 - "$BASE_SYMVERS" "$OUT/base.symvers" <<'PY'
import sys
from pathlib import Path
excluded = {
    "zte_misc_register_callback", "zte_misc_get_node_val", "zte_poweroff_charging_status",
    "zte_misc_register_owned", "zte_misc_unregister_owned",
    "zlog_client_notify", "zlog_client_record", "zlog_register_client",
    "zlog_unregister_client", "zlog_reset_client", "zlog_register_client_protected",
}
entries = {}
for line in Path(sys.argv[1]).read_text().splitlines():
    fields = line.split()
    if len(fields) < 4:
        raise SystemExit("Invalid symbol table")
    if fields[1] not in excluded:
        if fields[1] == "zlog_write_internal":
            if fields[0].lower() != "0xa6ebd9da":
                raise SystemExit("Unexpected zlog_exception CRC")
            fields[2] = "zlog_exception"
            line = "\t".join(fields) + "\t"
        if fields[1] in entries and entries[fields[1]].split()[0] != fields[0]:
            raise SystemExit("Conflicting CRC: " + fields[1])
        entries.setdefault(fields[1], line)
Path(sys.argv[2]).write_text("\n".join(entries.values()) + "\n")
PY
for n in 1 2; do
  D="$OUT/build-$n"
  mkdir -p "$D/tree/variants/protected" "$D/tree/drivers/zte_misc"
  cp -a "$ROOT/variants/protected/"{zte_misc,zlog_common,zlog_test} "$D/tree/variants/protected/"
  cp "$ROOT/drivers/zte_misc/zte_misc.h" "$D/tree/drivers/zte_misc/"
  cp "$OUT/base.symvers" "$D/providers.symvers"
  for module in zte_misc zlog_common zlog_test; do
    M="$D/tree/variants/protected/$module"
    make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
      M="$M" \
      KCFLAGS="-fmacro-prefix-map=$M=../soc-repo/drivers/soc/qcom -fdebug-prefix-map=$M=../soc-repo/drivers/soc/qcom" \
      KBUILD_EXTRA_SYMBOLS="$D/providers.symvers" modules > "$D/$module.log" 2>&1
    if [[ "$module" == zte_misc ]]; then
      # Consumers must use the exact CRCs of the provider already on the phone.
      diff -u <(modprobe --show-exports "$INSTALLED_ZTE_MISC" | sort) \
        <(modprobe --show-exports "$M/$module.ko" | sort)
    fi
    cat "$M/Module.symvers" >> "$D/providers.symvers"
  done
done
for module in zte_misc zlog_common zlog_test; do
  A="$OUT/build-1/tree/variants/protected/$module/$module.ko"
  B="$OUT/build-2/tree/variants/protected/$module/$module.ko"
  cmp "$A" "$B"
  sha256sum "$A"
done
