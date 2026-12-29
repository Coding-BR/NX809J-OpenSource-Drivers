#!/usr/bin/env bash
# Build generic kernel exports used by the SMMU proxy in an isolated output tree.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK:?}" "${OUT:?}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
MANIFEST="$ROOT/references/nx809j-smmu-generic-providers/sources.json"
python3 - "$KERNEL_SOURCE" "$MANIFEST" > "$OUT/objects.txt" <<'PY'
import hashlib,json,pathlib,sys
root=pathlib.Path(sys.argv[1])
for item in json.loads(pathlib.Path(sys.argv[2]).read_text()):
    for source in [item, *item.get("included_sources", [])]:
        path=root/source["kernel_path"]
        if hashlib.sha256(path.read_bytes()).hexdigest()!=source["sha256"]:
            raise SystemExit("Source hash mismatch: "+str(path))
    print(str(pathlib.Path(item["kernel_path"]).with_suffix(".o")))
PY
mapfile -t OBJECTS < "$OUT/objects.txt"
cp -a --reflink=auto "$KERNEL_OUT" "$OUT/kernel-out"
# Serial Kbuild avoids competing recursive jobs for arch/arm64/lib objects.
for object in "${OBJECTS[@]}"; do
 make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 \
  KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= \
  CONFIG_DEBUG_INFO_BTF_MODULES= -j1 "$object" >> "$OUT/build.log" 2>&1
done
python3 "$ROOT/tools/compare_smmu_generic_providers.py" --kernel-out "$OUT/kernel-out" \
 --stock "$STOCK" --output "$OUT/report.json"
