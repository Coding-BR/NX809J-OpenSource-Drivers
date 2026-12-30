#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Compare one source-derived type with stock CRCs. Never load the probe.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SECURE_SOURCE:?}" "${STOCK_DIR:?}" "${OUT:?}"
case "$OUT" in *" "*|*"("*|*")"*) echo "Use a simple output path" >&2; exit 1;; esac
python3 - "$ROOT" "$SECURE_SOURCE" <<'PY'
import hashlib, json, pathlib, sys
root, secure = map(pathlib.Path, sys.argv[1:])
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
for entry in json.loads((root / "references/nx809j-smcinvoke-type-probe/sources.json").read_text()):
    if digest(secure / entry["path"]) != entry["sha256"]:
        raise SystemExit("Secure source hash mismatch: " + entry["path"])
headers = {"smcinvoke_object.h", "smcinvoke.h", "qtee_shmbridge.h"}
for entry in json.loads((root / "references/nx809j-smmu-proxy/sources.json").read_text()):
    if pathlib.Path(entry["path"]).name in headers:
        if digest(root / entry["path"]) != entry["local_sha256"]:
            raise SystemExit("Header hash mismatch: " + entry["path"])
PY
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT/drivers/smmu_proxy_dlkm/tests/smcinvoke_abi_probe.c" "$OUT/probe.c"
printf 'obj-m += probe.o\n' > "$OUT/Makefile"
python3 - "$STOCK_DIR/smmu_proxy_dlkm.ko" "$OUT/providers.symvers" <<'PY'
import hashlib, pathlib, subprocess, sys
stock = pathlib.Path(sys.argv[1])
if hashlib.sha256(stock.read_bytes()).hexdigest() != "62636f43dcbf6f744765097afcce9e5ddf0de1ef04824493863e6c79b28879b0":
    raise SystemExit("Unexpected SMMU proxy")
lines = subprocess.check_output(["modprobe", "--show-modversions", str(stock)], text=True).splitlines()
versions = {n: c for c, n in (line.split() for line in lines)}
pathlib.Path(sys.argv[2]).write_text(versions["module_layout"] + "\tmodule_layout\tvmlinux\tEXPORT_SYMBOL\t\n")
PY
include="$ROOT/drivers/smmu_proxy_dlkm/include"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
    M="$OUT" KCFLAGS="-I$include -I$include/uapi/linux" \
    KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules > "$OUT/build.log" 2>&1
python3 - "$ROOT" "$STOCK_DIR" "$OUT" <<'PY'
import hashlib, json, pathlib, subprocess, sys
root, stock, out = map(pathlib.Path, sys.argv[1:])
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def crc(flag, path):
    lines = subprocess.check_output(["modprobe", flag, str(path)], text=True).splitlines()
    return {n: c for c, n in (line.split() for line in lines)}["get_client_env_object"]
consumer, provider = stock / "smmu_proxy_dlkm.ko", stock / "smcinvoke_dlkm.ko"
if digest(consumer) != "62636f43dcbf6f744765097afcce9e5ddf0de1ef04824493863e6c79b28879b0":
    raise SystemExit("Unexpected consumer")
if digest(provider) != "3ed1117ec313430311bf0bfe6914fb0fbc3d999ef889bb1f78ed4a883919d7f5":
    raise SystemExit("Unexpected provider")
values = {"consumer_crc": crc("--show-modversions", consumer),
          "provider_crc": crc("--show-exports", provider),
          "probe_crc": crc("--show-exports", out / "probe.ko")}
if len(set(values.values())) != 1:
    raise SystemExit("Type probe CRC mismatch: " + str(values))
report = {**values, "consumer_sha256": digest(consumer), "provider_sha256": digest(provider),
          "probe_source_sha256": digest(root / "drivers/smmu_proxy_dlkm/tests/smcinvoke_abi_probe.c"),
          "source_manifest_sha256": digest(root / "references/nx809j-smcinvoke-type-probe/sources.json"),
          "header_manifest_sha256": digest(root / "references/nx809j-smmu-proxy/sources.json"),
          "device_loaded": False, "scope": "Type-only probe; full provider implementation remains unverified."}
(out / "result.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
print("SMMU type probe matches stock CRC. Never load the probe.")
PY
