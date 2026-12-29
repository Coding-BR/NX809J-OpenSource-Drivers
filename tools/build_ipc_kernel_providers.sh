#!/usr/bin/env bash
# Compile the remaining generic IPC logging providers in an isolated build.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${VENDOR_BOOT:?}" "${BOOT_MANIFEST:?}" "${OUT:?}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
python3 - "$KERNEL_SOURCE" "$ROOT/references/nx809j-ipc-kernel-providers/sources.json" > "$OUT/objects.txt" <<'PY'
import hashlib,json,pathlib,sys
root=pathlib.Path(sys.argv[1])
for item in json.loads(pathlib.Path(sys.argv[2]).read_text()):
    path=root/item["kernel_path"]
    if hashlib.sha256(path.read_bytes()).hexdigest()!=item["sha256"]:
        raise SystemExit("Source hash mismatch: "+str(path))
    print(str(pathlib.Path(item["kernel_path"]).with_suffix(".o")))
PY
cp -a --reflink=auto "$KERNEL_OUT" "$OUT/kernel-out"
while read -r object; do
 make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 \
  KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= \
  CONFIG_DEBUG_INFO_BTF_MODULES= -j1 "$object" >> "$OUT/build.log" 2>&1
done < "$OUT/objects.txt"
python3 "$ROOT/tools/compare_ipc_kernel_providers.py" --kernel-out "$OUT/kernel-out" \
 --vendor-boot "$VENDOR_BOOT" --boot-manifest "$BOOT_MANIFEST" --output "$OUT/report.json"
