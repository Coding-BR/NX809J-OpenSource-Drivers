#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Compile source probes without linking a deployable module or touching the device.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${STOCK:?}" "${OUT:?}"
: "${TEST_PYTHON:=python3}"
case "$OUT" in *' '*|*'('*|*')'*) echo "Use an output path without spaces or parentheses" >&2; exit 1;; esac
mkdir "$OUT"
OUT=$(realpath "$OUT")
cp -a --reflink=auto "$KERNEL_OUT" "$OUT/kernel-out"
for run in first second; do
  D="$OUT/$run"
  mkdir "$D"
  "$TEST_PYTHON" - "$ROOT" "$D" <<'PY'
import hashlib, json, pathlib, shutil, sys
root, dest = map(pathlib.Path, sys.argv[1:])
base = "references/nx809j-oneplus-source-review/battery/"
manifest = json.loads((root / "references/nx809j-oneplus-source-review/sources.json").read_text())
entries = [e for e in manifest if e["local_path"].startswith(base)]
if len(entries) != 4:
    raise SystemExit("Unexpected source manifest")
for e in entries:
    src = root / e["local_path"]
    if hashlib.sha256(src.read_bytes()).hexdigest() != e["sha256"]:
        raise SystemExit("Source hash mismatch: " + str(src))
    target = dest / src.relative_to(root / base)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, target)
for name in ("zte_callbacks.c", "zte_battery_set_prop.c"):
    shutil.copyfile(root / "drivers/qti_battery_charger_probe" / name, dest / name)
(dest / "Makefile").write_text("obj-m += qti_battery_charger.o zte_callbacks.o zte_battery_set_prop.o\n")
PY
  flags="-fmacro-prefix-map=$D=/nx809j/probe -fdebug-prefix-map=$D=/nx809j/probe -I$D/include -DCONFIG_QTI_PMIC_GLINK=1 -DCONFIG_QTI_BATTERY_CHARGER=1 -DCONFIG_QCOM_PANEL_EVENT_NOTIFIER=1"
  for obj in qti_battery_charger.o zte_callbacks.o zte_battery_set_prop.o; do
    make -s -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 \
      KBUILD_GENDWARFKSYMS_STABLE=1 CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= \
      KBUILD_NOCMDDEP=1 M="$D" KCFLAGS="$flags" "$obj" >>"$D/build.log" 2>&1
  done
  for obj in qti_battery_charger zte_callbacks zte_battery_set_prop; do
    "$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" \
      --candidate "$D/$obj.o" >"$D/$obj.json"
  done
done
"$TEST_PYTHON" "$ROOT/tools/report_qti_battery_source_probe.py" --builds "$OUT" --stock "$STOCK" >"$OUT/report.json"
