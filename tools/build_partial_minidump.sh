#!/usr/bin/env bash
# Offline diagnostic only. Stock CRCs below are placeholders for comparison.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${OUT:?}" "${STOCK:?}" "${TEST_PYTHON:?}"
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
python3 - "$ROOT" "$OUT" "$STOCK" <<'PY'
import hashlib, json, pathlib, shutil, subprocess, sys
root, out, stock = map(pathlib.Path, sys.argv[1:])
m = json.loads((root / "references/nx809j-partial-candidates/minidump.json").read_text())
if hashlib.sha256(stock.read_bytes()).hexdigest() != m["stock_sha256"]:
    raise SystemExit("Unexpected stock module")
for entry in m["sources"]:
    src = root / entry["local_path"]
    if hashlib.sha256(src.read_bytes()).hexdigest() != entry["sha256"]:
        raise SystemExit("Source hash mismatch: " + str(src))
    target = out / "module" / entry["path"]
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, target)
shutil.copyfile(root / m["makefile"], out / "module/Makefile")
versions = subprocess.check_output(["modprobe", "--show-modversions", str(stock)], text=True)
# Diagnostic placeholders only. These do not establish provider ownership or CRC provenance.
lines = [line.split() for line in versions.splitlines()]
(out / "diagnostic.symvers").write_text("".join(
    f"{crc}\t{name}\tvmlinux\tEXPORT_SYMBOL\t\n" for crc, name in lines))
PY
cp -a --reflink=auto "$KERNEL_OUT" "$OUT/kernel-out"
make -C "$KERNEL_SOURCE" O="$OUT/kernel-out" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
 KBUILD_SYMTYPES=1 CONFIG_DEBUG_INFO_BTF= CONFIG_DEBUG_INFO_BTF_MODULES= M="$OUT/module" \
 KCFLAGS="-fmacro-prefix-map=$OUT/module=../soc-repo" KBUILD_EXTRA_SYMBOLS="$OUT/diagnostic.symvers" \
 -j4 modules > "$OUT/build.log" 2>&1
"$TEST_PYTHON" "$ROOT/tools/compare_ledtrig_functions.py" --stock "$STOCK" --candidate "$OUT/module/minidump.ko" > "$OUT/functions.json"
"$TEST_PYTHON" "$ROOT/tools/compare_module_runtime.py" --stock "$STOCK" --candidate "$OUT/module/minidump.ko" --codetag-lines > "$OUT/runtime.json"
python3 - "$OUT" <<'PY'
import json, pathlib, sys
out = pathlib.Path(sys.argv[1])
functions = json.loads((out / "functions.json").read_text())
runtime = json.loads((out / "runtime.json").read_text())
stock_count = sum(bool(v["stock"]) for v in functions.values())
bad = [k for k, v in functions.items() if v["stock"] and
       (not v["candidate"] or v["stock"]["raw_sha256"] != v["candidate"]["raw_sha256"])]
report = {"scope": "Partial diagnostic only. Stock CRC placeholders do not verify ABI or provider ownership.",
          "stock_sha256": runtime["stock_sha256"], "normalized_runtime_match": runtime["object_normalized_match"],
          "matching_function_bytes": stock_count - len(bad), "stock_function_count": stock_count,
          "mismatching_functions": bad, "provider_counts": {"stock_diagnostic": len((out / "diagnostic.symvers").read_text().splitlines())},
          "signed": False}
(out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
print(json.dumps(report, sort_keys=True))
PY
