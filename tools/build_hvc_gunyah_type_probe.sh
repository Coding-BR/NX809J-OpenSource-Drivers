#!/usr/bin/env bash
# Compare Gunyah declaration CRCs. The probe must never be loaded.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK:?}" "${OUT:?}"
case "$OUT" in *" "*|*"("*|*")"*) echo "Use an output path without spaces or parentheses" >&2; exit 1;; esac
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a "$ROOT/drivers/hvc-gunyah/include" "$OUT/include"
cp "$ROOT/drivers/hvc-gunyah/tests/gh_rm_type_probe.c" "$OUT/probe.c"
printf 'obj-m += probe.o\n' > "$OUT/Makefile"
awk -F '\t' '$2 !~ /^(gh_rm_register_notifier|gh_rm_unregister_notifier|ghd_rm_get_vmid|gh_rm_get_vm_name|gh_rm_console_open|gh_rm_console_close|gh_rm_console_write|gh_rm_console_flush)$/' "$SYMVERS" > "$OUT/providers.symvers"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 M="$OUT" \
 KCFLAGS="-I$OUT/include -DCONFIG_GH_RM_DRV_MODULE=1 -Wno-error=macro-redefined" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules
python3 - "$STOCK" "$OUT/probe.ko" "$OUT/result.json" <<'PY'
import json, subprocess, sys
from pathlib import Path
def versions(flag, path):
    rows = subprocess.check_output(["modprobe", flag, path], text=True).splitlines()
    return {name: crc for crc, name in (row.split() for row in rows)}
stock = versions("--show-modversions", sys.argv[1])
probe = versions("--show-exports", sys.argv[2])
expected = {"gh_rm_register_notifier", "gh_rm_unregister_notifier", "ghd_rm_get_vmid",
            "gh_rm_get_vm_name", "gh_rm_console_open", "gh_rm_console_close",
            "gh_rm_console_write", "gh_rm_console_flush"}
if set(probe) != expected:
    raise SystemExit("Unexpected probe exports")
rows = {name: {"stock": stock.get(name), "probe": probe[name],
               "match": stock.get(name) == probe[name]} for name in sorted(expected)}
result = {"match": all(row["match"] for row in rows.values()), "symbols": rows,
          "device_loaded": False}
Path(sys.argv[3]).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
if not result["match"]:
    raise SystemExit("Type probe CRC mismatch")
print("All eight type probe CRCs match. Never load the probe.")
PY
