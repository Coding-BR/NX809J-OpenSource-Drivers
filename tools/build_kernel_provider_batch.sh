#!/usr/bin/env bash
# Build selected kernel objects in a private output tree for ABI comparison.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK_MODULES:?}" "${OUT:?}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
MANIFEST="$ROOT/references/nx809j-kernel-provider-batch/sources.json"
python3 - "$KERNEL_SOURCE" "$MANIFEST" > "$OUT/objects.txt" <<'PY'
import hashlib,json,pathlib,sys
kernel=pathlib.Path(sys.argv[1])
for entry in json.loads(pathlib.Path(sys.argv[2]).read_text()):
    for source in [entry,*entry.get("included_sources",[])]:
        src=kernel/source["kernel_path"]
        if hashlib.sha256(src.read_bytes()).hexdigest()!=source["sha256"]:
            raise SystemExit("Source SHA-256 mismatch: "+str(src))
    print(str(pathlib.Path(entry["kernel_path"]).with_suffix(".o")))
PY
mapfile -t OBJECTS < "$OUT/objects.txt"
cp -a --reflink=auto "$KERNEL_OUT" "$OUT/kernel-out"
make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= -j"${JOBS:-4}" \
 "${OBJECTS[@]}" > "$OUT/build.log" 2>&1
QMI_REF="$ROOT/references/nx809j-qmi-provider"
python3 - "$ROOT" "$QMI_REF/sources.json" <<'PY'
import hashlib,json,pathlib,sys
root=pathlib.Path(sys.argv[1])
for entry in json.loads(pathlib.Path(sys.argv[2]).read_text()):
    path=root/entry["local_path"]
    if hashlib.sha256(path.read_bytes()).hexdigest()!=entry["sha256"]:
        raise SystemExit("QMI source SHA-256 mismatch: "+str(path))
PY
mkdir "$OUT/qmi"
cp "$QMI_REF/qmi_interface.c" "$QMI_REF/qmi.h" "$OUT/qmi/"
printf 'obj-m += qmi_interface.o\n' > "$OUT/qmi/Makefile"
make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= M="$OUT/qmi" \
 KCFLAGS="-include $OUT/qmi/qmi.h -DCONFIG_QCOM_QMI_HELPERS=1" qmi_interface.o > "$OUT/qmi-build.log" 2>&1
python3 "$ROOT/tools/compare_kernel_provider_abis.py" --kernel-source "$KERNEL_SOURCE" \
 --kernel-out "$OUT/kernel-out" --stock-modules "$STOCK_MODULES" --qmi-object "$OUT/qmi/qmi_interface.o" \
 --output "$OUT/report.json"
