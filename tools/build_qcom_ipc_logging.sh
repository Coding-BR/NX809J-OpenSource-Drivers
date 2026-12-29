#!/usr/bin/env bash
# Build and compare the IPC logging candidate locally. Never loads a module.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${VENDOR_BOOT:?}" "${BOOT_MANIFEST:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
REF="$ROOT/references/nx809j-sm8850-vendor-providers"
python3 - "$ROOT" "$REF/sources.json" "$OUT/module" <<'PY'
import hashlib,json,pathlib,shutil,sys
root,manifest,dest=map(pathlib.Path,sys.argv[1:])
needed={"kernel/trace/ipc_logging.c","kernel/trace/ipc_logging_debug.c",
        "kernel/trace/ipc_logging_private.h","include/linux/ipc_logging.h","include/soc/qcom/minidump.h"}
for entry in json.loads(manifest.read_text()):
    if entry["kernel_path"] not in needed: continue
    src=root/entry["local_path"]
    if hashlib.sha256(src.read_bytes()).hexdigest()!=entry["sha256"]:
        raise SystemExit("Source hash mismatch: "+str(src))
    dst=dest/entry["kernel_path"];dst.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(src,dst);needed.remove(entry["kernel_path"])
if needed: raise SystemExit("Missing source files: "+str(needed))
PY
cp "$ROOT/drivers/qcom_ipc_logging/Makefile" "$OUT/module/Makefile"

STOCK="$VENDOR_BOOT/qcom_ipc_logging.ko"
cp -a --reflink=auto "$KERNEL_OUT" "$OUT/kernel-out"
mkdir "$OUT/minidump-probe"
cp "$ROOT/tools/probes/minidump_type_probe.c" "$OUT/minidump-probe/"
printf 'obj-m += minidump_type_probe.o\nccflags-y += -I$(src)/../module/include -DCONFIG_QCOM_MINIDUMP=1\n' > "$OUT/minidump-probe/Makefile"
make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= \
 M="$OUT/minidump-probe" minidump_type_probe.o > "$OUT/minidump-probe/build.log" 2>&1
printf 'msm_minidump_add_region\nmsm_minidump_enabled\n' | \
 "$OUT/kernel-out/scripts/gendwarfksyms/gendwarfksyms" -s "$OUT/minidump-probe/minidump_type_probe.o" > "$OUT/minidump-type-versions.txt"
python3 "$ROOT/tools/prepare_ipc_logging_symvers.py" --vendor-boot "$VENDOR_BOOT" --boot-manifest "$BOOT_MANIFEST" \
 --minidump-type-versions "$OUT/minidump-type-versions.txt" \
 --source-report "$ROOT/validation/kernel-provider-batch-abis.json" \
 --source-report "$ROOT/validation/smmu-generic-kernel-provider-abis.json" \
 --source-report "$ROOT/validation/ipc-kernel-provider-abis.json" \
 --symvers "$OUT/providers.symvers" --output "$OUT/providers.json"
make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo" KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" \
 -j1 modules > "$OUT/build.log" 2>&1
CANDIDATE="$OUT/module/qcom_ipc_logging.ko"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$CANDIDATE" --codetag-lines > "$OUT/runtime.json"
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$CANDIDATE" > "$OUT/functions.json"
python3 "$ROOT/tools/report_ipc_logging_candidate.py" --stock "$STOCK" --candidate "$CANDIDATE" \
 --runtime "$OUT/runtime.json" --functions "$OUT/functions.json" --providers "$OUT/providers.json" --output "$OUT/report.json"
