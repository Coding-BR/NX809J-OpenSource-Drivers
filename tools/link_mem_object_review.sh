#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
set -euo pipefail
if [[ $# != 8 && $# != 9 ]]; then
  echo "Usage: $0 public-checkout kernel-source kernel-out new-output stock.ko si_core_module.ko qcom-scm.ko mem_buf_dev.ko OR stock.ko si_core.o si_core_async.o qcom-scm.ko mem_buf_dev.ko" >&2
  exit 2
fi
checkout=$(realpath "$1"); kernel=$(realpath "$2"); build=$(realpath "$3"); out=$(realpath -m "$4")
stock=$(realpath "$5")
if [[ $# == 8 ]]; then
  core_module=$(realpath "$6"); scm=$(realpath "$7"); buf=$(realpath "$8")
else
  core=$(realpath "$6"); async=$(realpath "$7"); scm=$(realpath "$8"); buf=$(realpath "$9")
fi
root=$(cd "$(dirname "$0")/.." && pwd)
expected=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["stock_sha256"])' "$root/validation/mem-object-kernel-crc.json")
[[ ! -e "$out" ]] || { echo "Output must be new" >&2; exit 2; }
[[ "$(sha256sum "$stock" | cut -d' ' -f1)" == "$expected" ]] || { echo "Stock hash mismatch" >&2; exit 2; }
mkdir "$out"
bash "$root/tools/build_mem_object_review.sh" "$checkout" "$kernel" "$build" "$out/module" mem_object
python3 "$root/tools/collect_kernel_import_crc.py" "$kernel" "$build" "$out/module/mem_object.o" "$stock" \
  "$out/kernel-crc.json" --build --build-log "$out/kernel-build.log"
make -C "$kernel" O="$build" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 \
  CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= -j4 kernel/module/version.o
python3 "$root/tools/build_source_kernel_symvers.py" --kernel "$kernel" --build "$build" \
  --report "$out/kernel-crc.json" --extra "$root/references/nx809j-msm-performance/kernel-extra.json" \
  --stock "$stock" --output "$out/kernel-source.symvers"
if [[ $# == 8 ]]; then
  python3 "$root/tools/assemble_source_module_symvers.py" --stock "$stock" --candidate "$out/module/mem_object.o" \
    --kernel-symvers "$out/kernel-source.symvers" --provider "si_core_module=$core_module" \
    --provider "qcom-scm=$scm" --provider "mem_buf_dev=$buf" --output "$out/providers.symvers" --evidence "$out/provider-evidence.json"
else
  python3 "$root/tools/assemble_mem_object_symvers.py" --stock "$stock" --candidate "$out/module/mem_object.o" \
    --kernel-build "$build" --kernel-symvers "$out/kernel-source.symvers" --si-core "$core" --si-async "$async" \
    --scm "$scm" --mem-buf "$buf" --output "$out/providers.symvers" --evidence "$out/provider-evidence.json"
fi
flags="-I$out/module/include -I$checkout/kernel_platform/common/include -fmacro-prefix-map=$out/module=../soc-repo/drivers/firmware/qcom/si_core/xts -fdebug-prefix-map=$out/module=../soc-repo/drivers/firmware/qcom/si_core/xts"
make -C "$kernel" O="$build" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 \
  M="$out/module" KCFLAGS="$flags" KBUILD_EXTRA_SYMBOLS="$out/providers.symvers" modules
python3 - "$stock" "$out/module/mem_object.ko" <<'PY'
import subprocess,sys
def versions(path, option):
    return {n:c.lower() for c,n in (line.split() for line in subprocess.check_output(['modprobe',option,path],text=True).splitlines())}
for option in ('--show-modversions','--show-exports'):
    if versions(sys.argv[1],option)!=versions(sys.argv[2],option):
        raise SystemExit('Linked version table differs: '+option)
print('Linked import and export versions match stock')
PY
