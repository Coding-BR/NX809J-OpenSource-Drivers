#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Compile source objects only. No module loading, signing or device access.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
echo "9c8d38a07997941c4b21a91f0b8edb86a11f91302734e709a856ad66a83cda0f  $STOCK" | sha256sum --check --status
echo "693d913d190eca8f0ff369869bae10e5be8bb221305de0654c48cace6ab17d5b  $KERNEL_OUT/.config" | sha256sum --check --status
clang --version | grep -q '12833971' || { echo "Unexpected Clang build" >&2; exit 1; }
"$TEST_PYTHON" - "$ROOT" <<'PY'
import hashlib, json, pathlib, sys
root = pathlib.Path(sys.argv[1])
for item in json.loads((root / "references/nx809j-qti-pmic-glink/sources.json").read_text()):
    if hashlib.sha256((root / item["path"]).read_bytes()).hexdigest() != item["local_sha256"]:
        raise SystemExit("Source hash mismatch: " + item["path"])
PY
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
for pass in 1 2; do
    module="$OUT/build-$pass"
    cp -a "$ROOT/drivers/qti-pmic-glink" "$module"
    make -s -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 \
      KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 \
      CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= M="$module" \
      KCFLAGS="-fmacro-prefix-map=$module=../soc-repo/drivers/soc/qcom -fdebug-prefix-map=$module=../soc-repo/drivers/soc/qcom -I$module/include -I$KERNEL_SOURCE -DCONFIG_IPC_LOGGING=1 -DCONFIG_QTI_PMIC_GLINK_MODULE=1 -DCONFIG_QCOM_RPROC_COMMON_MODULE=1 -include linux/of.h -Wno-error=macro-redefined" \
      qti_pmic_glink.o > "$module/build.log" 2>&1
done
cmp "$OUT/build-1/qti_pmic_glink.o" "$OUT/build-2/qti_pmic_glink.o"
"$TEST_PYTHON" "$ROOT/tools/compare_module_kcfi.py" --stock "$STOCK" \
  --candidate "$OUT/build-1/qti_pmic_glink.o" > "$OUT/kcfi.json"
"$TEST_PYTHON" "$ROOT/tools/check_zte_misc_kcfi.py" --stock "$STOCK" \
  --candidate "$OUT/build-1/qti_pmic_glink.o" \
  --symbol pmic_glink_register_client --symbol pmic_glink_unregister_client \
  --symbol pmic_glink_write > "$OUT/export-kcfi.json"
"$TEST_PYTHON" - "$OUT" "$STOCK" <<'PY'
import hashlib, json, pathlib, re, subprocess, sys
out, stock = map(pathlib.Path, sys.argv[1:])
cmd = (out / "build-1/.qti_pmic_glink.o.cmd").read_text()
generated = dict(re.findall(r"^#SYMVER (\S+) (0x[0-9a-f]+)$", cmd, re.M))
original = {n: c for c, n in (line.split() for line in subprocess.check_output(
    ["modprobe", "--show-exports", str(stock)], text=True).splitlines())}
if not generated or set(original) != set(generated):
    raise SystemExit("Export symbol coverage mismatch")
kcfi = json.loads((out / "kcfi.json").read_text())
if kcfi["differences"] or kcfi["stock_only"] or kcfi["candidate_only"]:
    raise SystemExit("KCFI prefix mismatch")
report = {"stock_sha256": hashlib.sha256(stock.read_bytes()).hexdigest(),
          "object_sha256": hashlib.sha256((out / "build-1/qti_pmic_glink.o").read_bytes()).hexdigest(),
          "identical_clean_objects": True, "shared_kcfi_prefixes": kcfi["shared_tag_count"],
          "export_crcs": {n: {"stock": original[n], "source": generated[n],
                              "match": original[n] == generated[n]} for n in sorted(original)},
          "scope": "Source object and KCFI prefixes only. No module linked or installed. KCFI does not establish structure layout or modversion compatibility."}
(out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
PY
