#!/usr/bin/env bash
# Offline type-visibility experiments only. Nothing is loaded or installed.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK_MODULES:?}" "${OUT:?}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
python3 - "$KERNEL_SOURCE" <<'PY'
import hashlib,pathlib,sys
p=pathlib.Path(sys.argv[1])/"drivers/base/core.c"
if hashlib.sha256(p.read_bytes()).hexdigest()!="64397a878c094bb860d8cbb7d08c5c0380d4656bc53e0f777e31f1f6666dc882":
    raise SystemExit("Unexpected core.c source hash")
PY
cp -a --reflink=auto "$KERNEL_OUT" "$OUT/kernel-out"
O="$OUT/kernel-out"
make -s -C "$KERNEL_SOURCE" O="$O" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 \
 CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= drivers/base/core.o > "$OUT/core-build.log" 2>&1
GEN="$O/scripts/gendwarfksyms/gendwarfksyms"
printf '%s\n' get_device put_device | "$GEN" -s "$O/drivers/base/core.o" > "$OUT/core-providers.symver"
for context in driver device core; do
 D="$OUT/$context"; mkdir "$D"
 printf 'obj-m += probe.o\n' > "$D/Makefile"
 python3 - "$ROOT" "$KERNEL_SOURCE" "$context" "$D/probe.c" <<'PY'
import pathlib,sys
root,kernel=map(pathlib.Path,sys.argv[1:3]); context=sys.argv[3]
if context=="driver":
    source=(root/"drivers/qti-pmic-glink/qti_pmic_glink.c").read_text()
    includes=[l for l in source.splitlines() if l.startswith("#include")]
elif context=="device":
    includes=["#include <linux/module.h>","#include <linux/device.h>"]
else:
    source=(kernel/"drivers/base/core.c").read_text().split("/* Device links support. */",1)[0]
    includes=[l for l in source.splitlines() if l.startswith("#include")]
if not any("qti_pmic_glink.h" in l for l in includes):
    includes.append("#include <linux/soc/qcom/qti_pmic_glink.h>")
body="""
struct device *probe_get_device(struct device *dev) { return dev; }
EXPORT_SYMBOL(probe_get_device);
void probe_put_device(struct device *dev) { }
EXPORT_SYMBOL(probe_put_device);
struct pmic_glink_client *probe_pmic_register(struct device *dev,
        const struct pmic_glink_client_data *client_data) { return (void *)0; }
EXPORT_SYMBOL(probe_pmic_register);
MODULE_LICENSE("GPL");
"""
pathlib.Path(sys.argv[4]).write_text("\n".join(includes)+"\n"+body)
PY
 make -s -C "$KERNEL_SOURCE" O="$O" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
  CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= M="$D" \
  KCFLAGS="-I$KERNEL_SOURCE/drivers/base -I$ROOT/drivers/qti-pmic-glink/include" probe.o > "$D/build.log" 2>&1
 printf '%s\n' probe_get_device probe_put_device probe_pmic_register | "$GEN" -s "$D/probe.o" > "$OUT/$context.symver"
done
python3 "$ROOT/tools/summarize_qti_pmic_glink_types.py" --out "$OUT" --stock-modules "$STOCK_MODULES"
