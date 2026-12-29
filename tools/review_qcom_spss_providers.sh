#!/usr/bin/env bash
# Compile source providers in a private output tree. No device operations.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK:?}" "${OUT:?}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
REF="$ROOT/references/nx809j-qcom-spss-provider-review"
python3 - "$ROOT" "$KERNEL_SOURCE" "$REF/sources.json" <<'PY'
import hashlib,json,pathlib,sys
root,kernel,manifest=map(pathlib.Path,sys.argv[1:])
for item in json.loads(manifest.read_text()):
    name=item["local_path"]
    path=kernel/name[7:] if name.startswith("kernel:") else root/name
    if hashlib.sha256(path.read_bytes()).hexdigest()!=item["sha256"]:
        raise SystemExit("Source SHA-256 mismatch: "+str(path))
PY
cp -a --reflink=auto "$KERNEL_OUT" "$OUT/kernel-out"
O="$OUT/kernel-out"
make -C "$KERNEL_SOURCE" O="$O" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 \
 CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= \
 KCFLAGS="-DCONFIG_QCOM_AOSS_QMP=1 -DCONFIG_QCOM_MDT_LOADER=1" \
 drivers/soc/qcom/qcom_aoss.o drivers/soc/qcom/mdt_loader.o > "$OUT/kernel-build.log" 2>&1
mkdir -p "$OUT/scm/include/soc/qcom" "$OUT/generated"
cp "$REF/qcom_scm.c" "$OUT/scm/"
cp "$REF/qseecom_scm.h" "$OUT/scm/include/soc/qcom/"
printf 'obj-m += qcom_scm.o\n' > "$OUT/scm/Makefile"
make -C "$KERNEL_SOURCE" O="$O" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 \
 CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= M="$OUT/scm" \
 KCFLAGS="-I$OUT/scm/include -I$KERNEL_SOURCE/drivers/firmware/qcom -DCONFIG_QCOM_SCM=1" \
 qcom_scm.o > "$OUT/scm-build.log" 2>&1
GEN="$O/scripts/gendwarfksyms/gendwarfksyms"
printf '%s\n' qmp_send qmp_get | "$GEN" -s "$O/drivers/soc/qcom/qcom_aoss.o" > "$OUT/generated/qcom_aoss.all.symver"
printf '%s\n' qcom_scm_is_available qcom_scm_pas_auth_and_reset qcom_scm_pas_shutdown qcom_scm_assign_mem | \
 "$GEN" -s "$OUT/scm/qcom_scm.o" > "$OUT/generated/qcom-scm.all.symver"
printf '%s\n' qcom_mdt_load | "$GEN" -s "$O/drivers/soc/qcom/mdt_loader.o" > "$OUT/generated/mdt_loader.all.symver"
python3 "$ROOT/tools/review_qcom_spss_provider_abis.py" --stock "$STOCK" --generated "$OUT/generated" --output "$OUT/matched"
