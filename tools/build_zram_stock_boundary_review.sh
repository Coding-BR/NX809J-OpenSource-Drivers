#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Offline only. Never loads a module or accesses a device.
set -euo pipefail
if [[ $# != 5 ]]; then
  echo "Usage: $0 kernel-source prepared-kernel-out source-provider.symvers stock.ko new-output" >&2
  exit 2
fi
root=$(cd "$(dirname "$0")/.." && pwd)
kernel=$(realpath "$1")
kout=$(realpath "$2")
versions=$(realpath "$3")
stock=$(realpath "$4")
out=$(realpath -m "$5")
python=${TEST_PYTHON:-python3}
[[ ! -e "$out" ]] || { echo "Output must be new" >&2; exit 2; }
echo "c9368b279bf150d6814f786549f4879ebf477a6ca12b275b06728e9e187ed87f  $versions" | sha256sum -c -
echo "6fc86c2ba579d6b3d7f4ec126bbf9a25bc3c185ecc7581ed9cec4d3311111f49  $stock" | sha256sum -c -
"$python" - "$root" <<'PY'
import hashlib, sys
from pathlib import Path
r = Path(sys.argv[1])
files = {
    "variants/nx809j-zram-port/zram_drv.c": "030d343c24ce5ea38e6996e2795c9f98a9450f594094e07048a4fe1bf400c834",
    "variants/oneplus-reference/zram-94d8/zcomp.c": "794445c5b07edf551f345bd74b0af36970871a03b4286748a96ca7ef503df2e4",
    "variants/oneplus-reference/zram-94d8/zcomp.h": "5635ddaa8fd3d8eeb3e5430cc9ae608f916c5dcaceaacf40bd01d612f3929cc1",
    "variants/oneplus-reference/zram-94d8/zram_drv.h": "dcbdf54aaed63d425d06e7c5f7f4ef9cd44bf2ff4a16e138079d2aefcb8d8a2d",
    "drivers/qpace-drv/qpace.h": "326ce62f81d7810e95907320d47aeec47e7f030502dcea3c186ca75018a1affd",
    "drivers/qpace-drv/qpace-constants.h": "4cd1b7b5941fe85b1b9db9c29e827cd3f38945644ffdf4928a9396e7e1db879a",
}
for name, expected in files.items():
    if hashlib.sha256((r / name).read_bytes()).hexdigest() != expected:
        raise SystemExit("Source hash mismatch: " + name)
PY
mkdir "$out"
cp -a --reflink=auto "$kout/." "$out/kernel-out"
for n in 1 2; do
  m="$out/module-$n"
  mkdir "$m"
  cp "$root/variants/oneplus-reference/zram-94d8/"{zcomp.c,zcomp.h,zram_drv.h} "$m/"
  cp "$root/drivers/qpace-drv/"{qpace.h,qpace-constants.h} "$m/"
  cp "$root/variants/nx809j-zram-port/zram_drv.c" "$m/"
  printf 'obj-m += zram.o\nzram-y := zcomp.o zram_drv.o\n' > "$m/Makefile"
  patch --batch --forward -d "$m" -p1 < "$root/references/nx809j-zram-source-probe/stock-boundary-experiment.patch"
  make -C "$kernel" O="$out/kernel-out" ARCH=arm64 LLVM=1 \
    KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 \
    CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= M="$m" \
    KBUILD_EXTRA_SYMBOLS="$versions" \
    KCFLAGS="-DCONFIG_QTI_PAGE_COMPRESSION_ENGINE=1 -DCONFIG_ZRAM_WRITEBACK=1 -fmacro-prefix-map=$m=../soc-repo/drivers/block/zram -fdebug-prefix-map=$m=../soc-repo/drivers/zte -fdebug-prefix-map=$out/kernel-out=../nx809j-kernel-out" \
    -j4 modules > "$out/build-$n.log" 2>&1
  cp "$m/zram.ko" "$out/build-$n.ko"
done
cmp "$out/build-1.ko" "$out/build-2.ko"
candidate="$out/build-1.ko"
echo '{}' > "$out/empty-symbol-map.json"
cd "$root"
for tool in compare_all_function_symbols compare_module_versions compare_module_metadata compare_module_kcfi; do
  "$python" "tools/$tool.py" --stock "$stock" --candidate "$candidate" > "$out/$tool.json"
done
"$python" tools/compare_module_runtime.py --stock "$stock" --candidate "$candidate" \
  --symbol-map "$out/empty-symbol-map.json" --codetag-lines --named-bss > "$out/runtime.json"
"$python" tools/compare_elf_alloc_image.py --before "$stock" --after "$candidate" > "$out/allocated.json"
"$python" tools/audit_zram_alloc_differences.py --stock "$stock" --candidate "$candidate" > "$out/allocated-differences.json"
"$python" tools/test_zram_backing_boundaries.py --stock "$stock" --candidate "$candidate" --output "$out/boundaries.json"
"$python" tools/test_zram_add_emulation.py --stock "$stock" --candidate "$candidate" --output "$out/creation.json"
"$python" - "$out" <<'PY'
import json, sys
from pathlib import Path
p = Path(sys.argv[1])
load = lambda n: json.loads((p / (n + ".json")).read_text())
assert load("runtime")["object_normalized_match"]
assert load("allocated")["different_relocation_entries"] == 0
assert set(load("allocated")["different_sections"]) <= {
    ".codetag.alloc_tags", ".modinfo", ".note.gnu.build-id", "__bug_table"}
assert load("compare_all_function_symbols")["match"]
assert all(v["match"] for v in load("compare_module_metadata")["metadata"].values())
diff = load("allocated-differences")
assert diff["modinfo_stock_only"] == ["built_with=DDK"] and not diff["modinfo_candidate_only"]
assert load("boundaries")["counts"] == {"match": 48, "unexpected": 0, "zero_page_guard": 0}
assert load("creation")["matching_sequences"] == load("creation")["total_sequences"]
assert not load("compare_module_kcfi")["differences"]
for group in ("imports", "exports"):
    v = load("compare_module_versions")[group]
    assert not v["stock_only"] and not v["candidate_only"]
print("Offline comparison passed. Hardware and provider equivalence remain unverified.")
PY
