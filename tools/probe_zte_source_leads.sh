#!/usr/bin/env bash
# Diagnostic only. Builds public source leads against stock import CRCs.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${VENDOR_BOOT:?}" "${TEST_PYTHON:?}" "${OUT:?}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp -a --reflink=auto "$KERNEL_OUT" "$OUT/kernel-out"
for module in zte_imem_info zte_sensor_sensitivity zte_ramdisk_reboot zte_ir zte_led; do
  work="$OUT/$module"
  mkdir "$work"
  python3 - "$ROOT" "$module" "$VENDOR_BOOT" "$work" <<'PY'
import hashlib, json, pathlib, shutil, subprocess, sys
root, name, boot, work = pathlib.Path(sys.argv[1]), sys.argv[2], pathlib.Path(sys.argv[3]), pathlib.Path(sys.argv[4])
entry = json.loads((root / "references/nx809j-zte-source-leads/manifest.json").read_text())["modules"][name]
source, stock = root / entry["local_path"], boot / (name + ".ko")
for path, digest in [(source, entry["source_sha256"]), (stock, entry["stock_sha256"])]:
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit("Hash mismatch: " + str(path))
shutil.copyfile(source, work / (name + ".c"))
(work / "Makefile").write_text("obj-m += " + name + ".o\nccflags-y += -I$(src) -I$(src)/include -I$(srctree) -Wno-error=visibility\n")
versions = subprocess.check_output(["modprobe", "--show-modversions", str(stock)], text=True)
(work / "diagnostic.symvers").write_text("".join(
    f"{crc}\t{symbol}\tvmlinux\tEXPORT_SYMBOL\t\n" for crc, symbol in (line.split() for line in versions.splitlines())))
PY
  make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 \
    KBUILD_GENDWARFKSYMS_STABLE=1 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= \
    CONFIG_DEBUG_INFO_BTF_MODULES= M="$work" KCFLAGS="-fmacro-prefix-map=$work=../soc-repo" \
    KBUILD_EXTRA_SYMBOLS="$work/diagnostic.symvers" KBUILD_MODPOST_WARN=1 -j4 modules > "$work/build.log" 2>&1
  "$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$VENDOR_BOOT/$module.ko" \
    --candidate "$work/$module.ko" > "$work/functions.json"
  "$TEST_PYTHON" "$ROOT/tools/compare_aarch64_module_layout.py" --stock "$VENDOR_BOOT/$module.ko" \
    --candidate "$work/$module.ko" > "$work/layout.json"
done
