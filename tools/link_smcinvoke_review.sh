#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
set -euo pipefail
if [[ $# != 9 ]]; then
  echo "Usage: $0 public-checkout kernel-source kernel-out new-output stock.ko si_core_module.ko mem_object.ko qcom-scm.ko qseecom_proxy.ko" >&2
  exit 2
fi
checkout=$(realpath "$1"); kernel=$(realpath "$2"); build=$(realpath "$3"); out=$(realpath -m "$4")
stock=$(realpath "$5"); core=$(realpath "$6"); mem=$(realpath "$7"); scm=$(realpath "$8"); proxy=$(realpath "$9")
root=$(cd "$(dirname "$0")/.." && pwd)
expected=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["stock_sha256"])' "$root/validation/smcinvoke-kernel-crc.json")
[[ ! -e "$out" ]] || { echo "Output must be new" >&2; exit 2; }
[[ "$(sha256sum "$stock" | cut -d' ' -f1)" == "$expected" ]] || { echo "Stock hash mismatch" >&2; exit 2; }
mkdir "$out"
bash "$root/tools/build_smcinvoke_review.sh" "$checkout" "$kernel" "$build" "$out/module"
python3 "$root/tools/collect_kernel_import_crc.py" "$kernel" "$build" "$out/module/smcinvoke_dlkm.o" "$stock" \
  "$out/kernel-crc.json" --build --build-log "$out/kernel-build.log"
make -C "$kernel" O="$build" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 \
  CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= -j4 kernel/module/version.o
python3 "$root/tools/build_source_kernel_symvers.py" --kernel "$kernel" --build "$build" \
  --report "$out/kernel-crc.json" --extra "$root/references/nx809j-msm-performance/kernel-extra.json" \
  --stock "$stock" --output "$out/kernel-source.symvers"
python3 "$root/tools/assemble_source_module_symvers.py" --stock "$stock" --candidate "$out/module/smcinvoke_dlkm.o" \
  --kernel-symvers "$out/kernel-source.symvers" --provider "si_core_module=$core" --provider "mem_object=$mem" \
  --provider "qcom-scm=$scm" --provider "qseecom_proxy=$proxy" --output "$out/providers.symvers" --evidence "$out/provider-evidence.json"
flags="-I$out/module -I$out/module/si_core_xts -I$out/module/linux -I$out/module/include -I$out/module/include/linux -I$out/module/include/uapi -I$out/module/include/uapi/linux -I$root/drivers/si_core_module/include -I$root/drivers/mem_object/include -I$checkout/kernel_platform/common/include -DCONFIG_QCOM_SI_CORE=1 -DCONFIG_QSEECOM_PROXY=1 -DCONFIG_QSEECOM_COMPAT=1 -fmacro-prefix-map=$out/module=../vendor/qcom/opensource/securemsm-kernel/smcinvoke -fdebug-prefix-map=$out/module=../vendor/qcom/opensource/securemsm-kernel/smcinvoke"
make -C "$kernel" O="$build" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 \
  M="$out/module" KCFLAGS="$flags" KBUILD_EXTRA_SYMBOLS="$out/providers.symvers" modules
python3 - "$stock" "$out/module/smcinvoke_dlkm.ko" <<'PY'
import subprocess,sys
def versions(path, option):
    return {n:c.lower() for c,n in (line.split() for line in subprocess.check_output(['modprobe',option,path],text=True).splitlines())}
for option in ('--show-modversions','--show-exports'):
    if versions(sys.argv[1],option)!=versions(sys.argv[2],option):
        raise SystemExit('Linked version table differs: '+option)
print('Linked import and export versions match stock')
PY
