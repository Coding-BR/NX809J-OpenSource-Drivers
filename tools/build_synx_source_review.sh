#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
set -euo pipefail
if [[ $# != 4 ]]; then
  echo "Usage: $0 nubia-header-checkout kernel-source kernel-out new-output" >&2
  exit 2
fi
headers=$(realpath "$1")
kernel=$(realpath "$2")
build=$(realpath "$3")
out=$(realpath -m "$4")
root=$(cd "$(dirname "$0")/.." && pwd)
[[ ! -e "$out" ]] || { echo "Output must be new" >&2; exit 2; }
python3 - "$root" "$headers" <<'PY'
import hashlib,json,subprocess,sys
from pathlib import Path
root,headers=map(Path,sys.argv[1:])
m=json.loads((root/'references/nx809j-synx-driver/sources.json').read_text())
for f in m:
    if hashlib.sha256((root/f['path']).read_bytes()).hexdigest()!=f['local_sha256']:
        raise SystemExit('Source hash mismatch: '+f['path'])
n=json.loads((root/'references/nx809j-kgsl-nubia/sources.json').read_text())
if subprocess.check_output(['git','-C',str(headers),'rev-parse','HEAD'],text=True).strip()!=n['revision']:
    raise SystemExit('Header checkout revision mismatch')
subprocess.run(['git','-C',str(headers),'diff','--quiet','HEAD','--','vendor/qcom/opensource/mm-drivers/hw_fence/include'],check=True)
PY
cp -a "$root/drivers/synx-driver" "$out"
cat > "$out/Kbuild" <<'KBUILD'
obj-m += synx-driver.o
synx-driver-y := msm/synx/synx.o msm/synx/synx_global.o msm/synx/synx_util.o \
  msm/synx/synx_debugfs.o msm/synx/synx_debugfs_util.o msm/synx/synx_compat.o \
  msm/synx/synx_test_ioctl.o
ccflags-y += -I$(src)/include -I$(src)/include/uapi -I$(src)/include/uapi/synx/media -I$(src)/msm/synx
KBUILD
flags="-fmacro-prefix-map=$out=../vendor/qcom/opensource/synx-kernel -fdebug-prefix-map=$out=../vendor/qcom/opensource/synx-kernel -I$headers/vendor/qcom/opensource/mm-drivers/hw_fence/include -DCONFIG_QTI_HW_FENCE=1 -DCONFIG_QCOM_RPROC_COMMON_MODULE=1 -DCONFIG_EXTENSIBLE_GLCOREDATA=1"
make -C "$kernel" O="$build" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
  KBUILD_SYMTYPES=1 M="$out" KCFLAGS="$flags" -j8 synx-driver.o
