#!/usr/bin/env bash
# Build and compare gh_msgq locally. Never load or install a module.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${VENDOR_BOOT:?}" "${BOOT_MANIFEST:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
python3 - "$ROOT" "$OUT/module" <<'PY'
import hashlib, json, pathlib, shutil, sys
root, dest = map(pathlib.Path, sys.argv[1:])
for entry in json.loads((root / "references/nx809j-gh-msgq/sources.json").read_text()):
    source = root / entry["local_path"]
    if hashlib.sha256(source.read_bytes()).hexdigest() != entry["sha256"]:
        raise SystemExit("Source hash mismatch: " + str(source))
    target = dest / entry["kernel_path"]
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
PY
cp "$ROOT/drivers/gh_msgq/Makefile" "$OUT/module/Makefile"
cp -a --reflink=auto "$KERNEL_OUT" "$OUT/kernel-out"
make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= \
 -j1 lib/kasprintf.o > "$OUT/build.log" 2>&1
STOCK="$VENDOR_BOOT/gh_msgq.ko"
python3 "$ROOT/tools/prepare_gh_msgq_symvers.py" --stock "$STOCK" --boot-manifest "$BOOT_MANIFEST" \
 --kernel-source "$KERNEL_SOURCE" --kernel-out "$OUT/kernel-out" \
 --kernel-provider "$ROOT/references/nx809j-gh-msgq/kernel-provider.json" \
 --source-report "$ROOT/validation/kernel-provider-batch-abis.json" \
 --source-report "$ROOT/validation/smmu-generic-kernel-provider-abis.json" \
 --source-report "$ROOT/validation/ipc-kernel-provider-abis.json" \
 --symvers "$OUT/providers.symvers" --output "$OUT/providers.json"
make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo" KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" \
 -j1 modules >> "$OUT/build.log" 2>&1
CANDIDATE="$OUT/module/gh_msgq.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
python3 "$ROOT/tools/report_gh_msgq_candidate.py" --stock "$STOCK" --candidate "$CANDIDATE" \
 --runtime "$OUT/runtime.json" --functions "$OUT/functions.json" --providers "$OUT/providers.json" --output "$OUT/report.json"
