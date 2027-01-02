#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Compare real source builds under three Clang debug-information modes.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${PMIC_BUILD:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
case "$OUT" in *' '*|*'('*|*')'*) echo "Use an output path without spaces or parentheses" >&2; exit 1;; esac
mkdir "$OUT"
OUT=$(realpath "$OUT")
cp -a --reflink=auto "$KERNEL_OUT" "$OUT/kernel-out"
B="$OUT/kernel-out"
for mode in baseline standalone alltypes; do
  D="$OUT/$mode"
  mkdir "$D"
  "$TEST_PYTHON" - "$ROOT" "$D" "$PMIC_BUILD" "$STOCK" <<'PY'
import hashlib, json, pathlib, shutil, sys
root, dest, build, stock = map(pathlib.Path, sys.argv[1:])
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
config = json.loads((root / "references/nx809j-qti-pmic-glink-ssr-source-review/diagnostic.json").read_text())
report = json.loads((build / "report.json").read_text())
if sha(stock) != config["stock_sha256"] or sha(build / "module/qti_pmic_glink.ko") != report["candidate_sha256"]:
    raise SystemExit("Unexpected stock or source build")
for entry in json.loads((root / "references/nx809j-qti-pmic-glink-ssr-source-review/sources.json").read_text()):
    src, target = root / entry["path"], pathlib.Path(entry["target"])
    if sha(src) != entry["sha256"] or target.is_absolute() or ".." in target.parts:
        raise SystemExit("Invalid source manifest")
    dst = dest / target
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)
PY
  case "$mode" in baseline) flag=;; standalone) flag=-fstandalone-debug;; alltypes) flag=-fno-eliminate-unused-debug-types;; esac
  flags="-fmacro-prefix-map=$D=../soc-repo/drivers/soc/qcom -fdebug-prefix-map=$D=../soc-repo/drivers/zte -I$D/include -I$D -DCONFIG_IPC_LOGGING=1 -DCONFIG_QTI_PMIC_GLINK_MODULE=1 -DCONFIG_QCOM_RPROC_COMMON_MODULE=1 -include $D/build-config.h -Wno-error=macro-redefined $flag"
  make -s -C "$KERNEL_SOURCE" O="$B" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
    KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= KBUILD_NOCMDDEP=1 \
    M="$D" KCFLAGS="$flags" KBUILD_EXTRA_SYMBOLS="$PMIC_BUILD/providers.symvers" modules >"$D/build.log" 2>&1
  C="$D/qti_pmic_glink.ko"
  "$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$C" >"$D/functions.json"
  "$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$C" --codetag-lines --named-bss >"$D/runtime.json"
  "$TEST_PYTHON" "$ROOT/tools/check_zte_misc_kcfi.py" --stock "$STOCK" --candidate "$C" \
    --symbol pmic_glink_register_client --symbol pmic_glink_unregister_client --symbol pmic_glink_write >"$D/kcfi.json"
done
"$TEST_PYTHON" "$ROOT/tools/report_pmic_debug_visibility.py" --builds "$OUT" --stock "$STOCK" >"$OUT/report.json"
