#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Compare type-only IPA exports with the stock consumer and provider. Never load.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
: "${KERNEL_SOURCE:?}" "${KERNEL_OUT:?}" "${SYMVERS:?}" "${STOCK_DIR:?}" "${VENDOR_SOURCE:?}" "${OUT:?}"
case "$OUT" in *" "*|*"("*|*")"*) echo "Use a simple output path" >&2; exit 1;; esac
python3 - "$ROOT" "$VENDOR_SOURCE" <<'PY'
import hashlib, json, pathlib, sys
root, vendor = map(pathlib.Path, sys.argv[1:])
for entry in json.loads((root / "references/nx809j-rmnet-ipa-abi/sources.json").read_text()):
    if hashlib.sha256((vendor / entry["path"]).read_bytes()).hexdigest() != entry["sha256"]:
        raise SystemExit("IPA source hash mismatch: " + entry["path"])
PY
mkdir "$OUT"
OUT=$(cd "$OUT" && pwd)
cp "$ROOT/drivers/rmnet-ctl/tests/ipa_abi_probe.c" "$OUT/ipa_probe.c"
printf 'obj-m += ipa_probe.o\n' > "$OUT/Makefile"
awk -F '\t' '$2 != "ipa_register_ipa_ready_cb" && $2 != "ipa_register_rmnet_ctl_cb" && $2 != "ipa_unregister_rmnet_ctl_cb" && $2 != "ipa_rmnet_ctl_xmit"' "$SYMVERS" > "$OUT/providers.symvers"
make -C "$KERNEL_SOURCE" O="$KERNEL_OUT" ARCH=arm64 LLVM=1 KBUILD_GENDWARFKSYMS_STABLE=1 \
    M="$OUT" KBUILD_EXTRA_SYMBOLS="$OUT/providers.symvers" modules > "$OUT/build.log" 2>&1
python3 - "$ROOT" "$STOCK_DIR" "$OUT" <<'PY'
import hashlib, json, pathlib, subprocess, sys
root, stock, out = map(pathlib.Path, sys.argv[1:])
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def versions(flag, path):
    lines = subprocess.check_output(["modprobe", flag, str(path)], text=True).splitlines()
    return {name: crc for crc, name in (line.split() for line in lines)}
consumer, provider = stock / "rmnet_ctl.ko", stock / "ipam.ko"
if digest(consumer) != "a8a9abf6dfea23aa5c94705ea9e8cb14aef1a1e3b9c915f99fc4ba0e7632167c":
    raise SystemExit("Unexpected RMNET module")
with (root / "inventory/vendor_dlkm.csv").open() as stream:
    import csv
    inventory = {row["file"]: row["sha256"] for row in csv.DictReader(stream)}
if digest(provider) != inventory["ipam.ko"]:
    raise SystemExit("Unexpected IPA provider")
imports = versions("--show-modversions", consumer)
exports = versions("--show-exports", provider)
probe = versions("--show-exports", out / "ipa_probe.ko")
names = ("ipa_register_ipa_ready_cb", "ipa_register_rmnet_ctl_cb",
         "ipa_unregister_rmnet_ctl_cb", "ipa_rmnet_ctl_xmit")
checks = {name: {"stock_import_crc": imports[name], "stock_provider_crc": exports[name],
                 "probe_crc": probe[name], "probe_match": probe[name] == imports[name],
                 "stock_provider_match": exports[name] == imports[name]} for name in names}
if not all(c["stock_provider_match"] for c in checks.values()):
    raise SystemExit("Stock provider CRC mismatch")
report = {"consumer_sha256": digest(consumer), "provider_sha256": digest(provider),
          "source_manifest_sha256": digest(root / "references/nx809j-rmnet-ipa-abi/sources.json"),
          "probe_source_sha256": digest(root / "drivers/rmnet-ctl/tests/ipa_abi_probe.c"),
          "checks": checks, "device_loaded": False,
          "scope": "Type-only stubs. A probe mismatch does not establish provider incompatibility."}
(out / "result.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
print("IPA probe matches", sum(c["probe_match"] for c in checks.values()), "of", len(checks))
PY
