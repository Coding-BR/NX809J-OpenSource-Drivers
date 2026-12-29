#!/usr/bin/env bash
# Compile the five source objects without loading or installing any module.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK_MODULES:?}" "${OUT:?}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
REF="$ROOT/references/nx809j-sm8850-vendor-providers"
python3 - "$ROOT" "$REF/sources.json" "$OUT/source" <<'PY'
import hashlib,json,pathlib,shutil,sys
root,manifest,dest=map(pathlib.Path,sys.argv[1:])
for entry in json.loads(manifest.read_text()):
    src=root/entry["local_path"]
    if hashlib.sha256(src.read_bytes()).hexdigest()!=entry["sha256"]:
        raise SystemExit("Source hash mismatch: "+str(src))
    dst=dest/entry["kernel_path"]
    dst.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(src,dst)
PY
cat > "$OUT/source/Makefile" <<'EOF'
obj-m += gh_msgq.o mem_buf_dma_buf.o qcom_sg_ops.o ipc_logging.o ipc_logging_debug.o
ccflags-y += -I$(src)/include -I$(src)/arch/arm64/include
ccflags-y += -DCONFIG_QCOM_MEM_BUF=1 -DCONFIG_QCOM_MEM_BUF_DEV=1
ccflags-y += -DCONFIG_GH_MSGQ=1 -DCONFIG_GH_RM_DRV=1 -DCONFIG_QTI_SMMU_PROXY=1
ccflags-y += -DCONFIG_IPC_LOGGING=1 -DCONFIG_QCOM_MINIDUMP=1 -DCONFIG_IPC_LOG_MINIDUMP_BUFFERS=16
EOF
cp -a --reflink=auto "$KERNEL_OUT" "$OUT/kernel-out"
for object in drivers/virt/gunyah/gh_msgq.o drivers/soc/qcom/mem_buf/mem_buf_dma_buf.o \
 drivers/dma-buf/heaps/qcom_sg_ops.o kernel/trace/ipc_logging.o kernel/trace/ipc_logging_debug.o; do
 make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 \
  KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= \
  CONFIG_DEBUG_INFO_BTF_MODULES= KCFLAGS=-Wno-error=unused-but-set-parameter \
  M="$OUT/source" -j1 "$object" >> "$OUT/build.log" 2>&1
done
python3 "$ROOT/tools/compare_sm8850_vendor_providers.py" --source-out "$OUT/source" \
 --kernel-out "$OUT/kernel-out" --stock-modules "$STOCK_MODULES" --output "$OUT/report.json"
