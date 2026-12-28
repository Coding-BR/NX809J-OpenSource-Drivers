#!/usr/bin/env bash
# Compare IPC logging types with stock imports. Never load this probe.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK_DIR:?}" "${OUT:?}"
case "$OUT" in *" "*|*"("*|*")"*) echo "Use an output path without spaces or parentheses" >&2; exit 1;; esac
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT/drivers/rmnet-ctl/tests/ipc_logging_abi_probe.c" "$OUT/ipc_probe.c"
printf 'obj-m += ipc_probe.o\n' > "$OUT/Makefile"
awk -F '\t' '$2 != "ipc_log_context_create" && $2 != "ipc_log_context_destroy" && $2 != "ipc_log_string"' "$SYMVERS" > "$OUT/providers.symvers"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 M="$OUT" KCFLAGS="-I$ROOT/drivers/rmnet-ctl/include -DCONFIG_IPC_LOGGING=1" \
 KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules
python3 - "$STOCK_DIR" "$OUT/ipc_probe.ko" "$OUT/result.json" <<'PY'
import json,subprocess,sys
from pathlib import Path
def read(flag,path):
    lines=subprocess.check_output(["modprobe",flag,str(path)],text=True).splitlines()
    return {name:crc for crc,name in (line.split() for line in lines)}
stock=Path(sys.argv[1]); probe=read("--show-exports",sys.argv[2])
checks={}
for module,names in {"rmnet_ctl":("ipc_log_context_create","ipc_log_context_destroy","ipc_log_string"),
                     "msm_geni_serial":("ipc_log_context_create","ipc_log_string")}.items():
    versions=read("--show-modversions",stock/(module+".ko"))
    checks[module]={name:{"stock_crc":versions.get(name),"probe_crc":probe.get(name),
                         "match":name in versions and versions[name]==probe.get(name)} for name in names}
Path(sys.argv[3]).write_text(json.dumps({"checks":checks,"device_loaded":False},indent=2,sort_keys=True)+"\n")
if not all(c["match"] for group in checks.values() for c in group.values()):
    raise SystemExit("CRC mismatch")
print("IPC logging probe matches stock imports. Do not load the probe.")
PY
