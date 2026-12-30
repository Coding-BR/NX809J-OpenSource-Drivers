#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
set -euo pipefail
if [[ $# != 8 ]]; then
  echo "Usage: $0 public-checkout kernel-source kernel-out new-output stock.ko smcinvoke_dlkm.ko qcom-scm.ko qseecom_proxy.ko" >&2
  exit 2
fi
checkout=$(realpath "$1"); kernel=$(realpath "$2"); build=$(realpath "$3"); out=$(realpath -m "$4")
stock=$(realpath "$5"); smci=$(realpath "$6"); scm=$(realpath "$7"); proxy=$(realpath "$8")
root=$(cd "$(dirname "$0")/.." && pwd)
expected=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["stock_sha256"])' "$root/validation/hdcp-kernel-crc.json")
[[ ! -e "$out" ]] || { echo "Output must be new" >&2; exit 2; }
[[ "$(sha256sum "$stock" | cut -d' ' -f1)" == "$expected" ]] || { echo "Stock hash mismatch" >&2; exit 2; }
mkdir "$out"
bash "$root/tools/build_hdcp_review.sh" "$checkout" "$kernel" "$build" "$out/module"
python3 "$root/tools/collect_kernel_import_crc.py" "$kernel" "$build" "$out/module/hdcp_qseecom_dlkm.o" "$stock" \
  "$out/kernel-crc.json" --build --build-log "$out/kernel-build.log"
make -C "$kernel" O="$build" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 \
  CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= -j4 kernel/module/version.o
python3 "$root/tools/build_source_kernel_symvers.py" --kernel "$kernel" --build "$build" \
  --report "$out/kernel-crc.json" --extra "$root/references/nx809j-msm-performance/kernel-extra.json" \
  --stock "$stock" --output "$out/kernel-source.symvers"
python3 "$root/tools/assemble_source_module_symvers.py" --stock "$stock" --candidate "$out/module/hdcp_qseecom_dlkm.o" \
  --kernel-symvers "$out/kernel-source.symvers" --provider "smcinvoke_dlkm=$smci" \
  --provider "qcom-scm=$scm" --provider "qseecom_proxy=$proxy" --output "$out/providers.symvers" --evidence "$out/provider-evidence.json"
flags="-I$out/module -I$out/module/include -I$root/drivers/smcinvoke_dlkm -I$root/drivers/smcinvoke_dlkm/include/linux -I$root/drivers/smcinvoke_dlkm/linux -I$root/drivers/si_core_module/include -I$root/drivers/mem_object/include -I$checkout/kernel_platform/common/include -DCONFIG_HDCP_QSEECOM=1 -fmacro-prefix-map=$out/module=../vendor/qcom/opensource/securemsm-kernel/hdcp -fdebug-prefix-map=$out/module=../vendor/qcom/opensource/securemsm-kernel/hdcp"
make -C "$kernel" O="$build" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 \
  M="$out/module" KCFLAGS="$flags" KBUILD_EXTRA_SYMBOLS="$out/providers.symvers" modules
python3 - "$stock" "$out/module/hdcp_qseecom_dlkm.ko" <<'PY'
import subprocess,sys
def versions(path, option):
    return {n:c.lower() for c,n in (line.split() for line in subprocess.check_output(['modprobe',option,path],text=True).splitlines())}
for option in ('--show-modversions','--show-exports'):
    if versions(sys.argv[1],option)!=versions(sys.argv[2],option):
        raise SystemExit('Linked version table differs: '+option)
print('Linked import and export versions match stock')
PY
