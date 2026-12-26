#!/usr/bin/env bash
# Offline experimental build only. Requires a prepared ARM64 kernel build tree.
set -euo pipefail
: "${KERNEL_SOURCE:?Set KERNEL_SOURCE}"
: "${KERNEL_OUT:?Set KERNEL_OUT}"
: "${SYMVERS:?Set SYMVERS to the diagnostic table with zlog_exception provider}"
: "${STOCK:?Set STOCK to the original zlog_common.ko}"
: "${CONSUMERS:?Set CONSUMERS to the directory of seven local consumer modules}"
: "${OUT:?Set OUT to a fresh build directory without spaces}"
: "${OBJDUMP:=llvm-objdump}"
ROOT=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p "$OUT/base"
if [[ -e "$OUT/base/zlog_common.o" ]]; then
  echo "Use a fresh OUT directory" >&2
  exit 1
fi
cp "$ROOT"/drivers/zlog_common/{Makefile,zlog_common.c,zlog_common.h} "$OUT/base/"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" M="$OUT/base" ARCH=arm64 LLVM=1 \
  KBUILD_EXTRA_SYMBOLS="$SYMVERS" modules
cp "$OUT/base/zlog_common.ko" "$OUT/unbridged.ko"
python3 "$ROOT/tools/audit_zlog_consumers.py" --directory "$CONSUMERS" \
  --stock "$STOCK" --candidate "$OUT/base/zlog_common.ko" --objdump "$OBJDUMP" > "$OUT/audit.json"
python3 "$ROOT/tools/prepare_zlog_abi_bridge.py" --stock "$STOCK" \
  --candidate "$OUT/base/zlog_common.ko" --audit "$OUT/audit.json" \
  --mod-c "$OUT/base/zlog_common.mod.c" --output "$OUT/bridged.mod.c" > "$OUT/bridge.json"
cp "$OUT/bridged.mod.c" "$OUT/base/zlog_common.mod.c"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" M="$OUT/base" ARCH=arm64 LLVM=1 \
  KBUILD_EXTRA_SYMBOLS="$SYMVERS" modules
python3 "$ROOT/tools/compare_module_versions.py" --stock "$STOCK" \
  --candidate "$OUT/base/zlog_common.ko" > "$OUT/versions.json"
python3 "$ROOT/tools/audit_zlog_consumers.py" --directory "$CONSUMERS" \
  --stock "$STOCK" --candidate "$OUT/base/zlog_common.ko" --objdump "$OBJDUMP" > "$OUT/final-audit.json"
python3 - "$OUT" <<'PY'
import json, sys
from pathlib import Path
from elftools.elf.elffile import ELFFile
out = Path(sys.argv[1])
def executable_sections(path):
    with path.open("rb") as f:
        elf = ELFFile(f)
        return {s.name: s.data() for s in elf.iter_sections()
                if s["sh_flags"] & 4 and s["sh_type"] == "SHT_PROGBITS"}
if executable_sections(out / "unbridged.ko") != executable_sections(out / "base/zlog_common.ko"):
    raise SystemExit("Executable section bytes changed")
v = json.loads((out / "versions.json").read_text())
if len(v["exports"]["matching"]) != 5 or v["exports"]["crc_differences"]:
    raise SystemExit("Export CRC verification failed")
stock = json.loads((out / "audit.json").read_text())["stock_exports"]
lines = []
seen = set()
for line in (out / "base/Module.symvers").read_text().splitlines(keepends=True):
    parts = line.split("\t")
    if len(parts) >= 4 and parts[1] in stock:
        parts[0] = stock[parts[1]]
        seen.add(parts[1])
    lines.append("\t".join(parts))
if seen != set(stock):
    raise SystemExit("Incomplete bridge symbol table")
(out / "bridge-exports.symvers").write_text("".join(lines))
print("Experimental bridge: 5/5 export CRCs match. Runtime unverified.")
PY
