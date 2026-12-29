#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Build local copies for offline comparison. No device operations.
set -euo pipefail
if [[ $# != 5 ]]; then
    echo "Usage: $0 PREPARED_KERNEL_SOURCE PREPARED_KERNEL_OUT CLANG_BIN STOCK_MODULE_DIR NEW_OUTPUT_DIR" >&2
    exit 2
fi
root=$(cd "$(dirname "$0")/.." && pwd)
kernel=$(realpath "$1")
kernel_out=$(realpath "$2")
clang_bin=$(realpath "$3")
stock=$(realpath "$4")
mkdir "$5"
out=$(realpath "$5")
export PATH="$clang_bin:$PATH"
python3 - "$root/references/nx809j-wireless-stack/sources.json" "$kernel" <<'PY'
import hashlib, json, sys
from pathlib import Path
manifest = json.loads(Path(sys.argv[1]).read_text())
root = Path(sys.argv[2])
for entry in manifest["files"]:
    path = root / entry["path"]
    if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
        raise SystemExit("Source mismatch " + entry["path"])
PY
cp -a --reflink=auto "$kernel_out" "$out/kernel-out"
cp -a "$kernel/net/wireless" "$out/wireless"
cp -a "$kernel/net/mac80211" "$out/mac80211"
# Symbol protection policy is outside this offline ABI comparison.
# Avoid requiring the device's unavailable protected-module list.
"$kernel/scripts/config" --file "$out/kernel-out/.config" \
    -e WLAN -m CFG80211 -m MAC80211 -e NL80211_TESTMODE -d CFG80211_CRDA_SUPPORT \
    -e DEBUG_INFO_BTF -e DEBUG_INFO_BTF_MODULES -e MODULE_ALLOW_BTF_MISMATCH \
    -e SCHED_CLASS_EXT -e EXT_GROUP_SCHED \
    --set-str MODULE_SIG_PROTECT_LIST ""
# prepare0 supplies generated headers without requiring a full vmlinux or
# resolve_btfids. The input must already be a prepared kernel output.
make -C "$kernel" O="$out/kernel-out" ARCH=arm64 LLVM=1 \
    olddefconfig prepare0 > "$out/prepare.log" 2>&1
grep -qx 'CONFIG_CFG80211=m' "$out/kernel-out/.config"
grep -qx 'CONFIG_MAC80211=m' "$out/kernel-out/.config"
grep -qx 'CONFIG_DEBUG_INFO_BTF_MODULES=y' "$out/kernel-out/.config"
python3 "$root/tools/imem_diagnostic_symvers.py" "$stock" "$out/base.symvers"
args=()
while read -r crc name; do args+=(--inferred "$name=rfkill"); done < <(
    modprobe --show-modversions "$stock/cfg80211.ko" | grep -E '[[:space:]]rfkill_')
python3 "$root/tools/prepare_module_symvers.py" --input "$out/base.symvers" \
    --output "$out/cfg-providers.symvers" --exclude "$stock/cfg80211.ko" "${args[@]}"
make -j"${JOBS:-8}" -C "$kernel" O="$out/kernel-out" ARCH=arm64 LLVM=1 \
    KBUILD_GENDWARFKSYMS_STABLE=1 M="$out/wireless" \
    KBUILD_EXTRA_SYMBOLS="$out/cfg-providers.symvers" modules > "$out/cfg-build.log" 2>&1
args=()
while read -r crc name; do args+=(--inferred "$name=libarc4"); done < <(
    modprobe --show-modversions "$stock/mac80211.ko" | grep -E '[[:space:]]arc4_')
python3 "$root/tools/prepare_module_symvers.py" --input "$out/base.symvers" \
    --output "$out/mac-stock-providers.symvers" --exclude "$stock/mac80211.ko" \
    --provider "cfg80211=$stock/cfg80211.ko" "${args[@]}"
python3 - "$out" "$stock" <<'PY'
import subprocess, sys
from pathlib import Path
out, stock = map(Path, sys.argv[1:])
rows = subprocess.check_output(
    ["modprobe", "--show-exports", str(stock / "cfg80211.ko")], text=True)
old = {line.split()[1] for line in rows.splitlines()}
lines = []
for line in (out / "mac-stock-providers.symvers").read_text().splitlines():
    fields = line.split()
    if len(fields) > 2 and fields[1] in old:
        continue
    lines.append(line)
for line in (out / "wireless/Module.symvers").read_text().splitlines():
    fields = line.split("\t")
    fields[2] = "cfg80211"
    lines.append("\t".join(fields))
(out / "mac-candidate-providers.symvers").write_text("\n".join(lines) + "\n")
PY
make -j"${JOBS:-8}" -C "$kernel" O="$out/kernel-out" ARCH=arm64 LLVM=1 \
    KBUILD_GENDWARFKSYMS_STABLE=1 M="$out/mac80211" \
    KBUILD_EXTRA_SYMBOLS="$out/mac-candidate-providers.symvers" modules > "$out/mac-build.log" 2>&1
echo "Offline candidates in $out/wireless and $out/mac80211"
