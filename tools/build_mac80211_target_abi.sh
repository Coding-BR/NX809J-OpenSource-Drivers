#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Build an offline mac80211 candidate with the target export ABI.
set -euo pipefail
if [[ $# != 5 ]]; then
    echo "Usage: $0 KERNEL_SOURCE PREPARED_KERNEL_OUT CLANG_BIN MAC_PROVIDER_SYMVERS NEW_OUTPUT" >&2
    exit 2
fi
root=$(cd "$(dirname "$0")/.." && pwd)
kernel=$(realpath "$1")
kernel_out=$(realpath "$2")
clang_bin=$(realpath "$3")
providers=$(realpath "$4")
patch_file="$root/references/nx809j-wireless-stack/pre-epcs-abi.patch"
echo "6f0a6bd4f1b3d689f7124975d21b9d772dda0d252f52a0f7092b54b65b6313be  $patch_file" | sha256sum --check --status
python3 - "$root/references/nx809j-wireless-stack/sources.json" "$kernel" <<'PY'
import hashlib, json, sys
from pathlib import Path
manifest = json.loads(Path(sys.argv[1]).read_text())
for entry in manifest["files"]:
    path = Path(sys.argv[2]) / entry["path"]
    if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
        raise SystemExit("Source mismatch " + entry["path"])
PY
mkdir "$5"
out=$(realpath "$5")
mkdir "$out/net"
cp -a --reflink=auto "$kernel_out" "$out/kernel-out"
cp -a "$kernel/net/mac80211" "$out/net/"
patch --batch --fuzz=0 -p1 -d "$out" < "$patch_file"
export PATH="$clang_bin:$PATH"
"$kernel/scripts/config" --file "$out/kernel-out/.config" \
    -d MAC80211_RC_MINSTREL -d MAC80211_RC_DEFAULT_MINSTREL
make -C "$kernel" O="$out/kernel-out" ARCH=arm64 LLVM=1 \
    olddefconfig prepare0 > "$out/prepare.log" 2>&1
grep -qx '# CONFIG_MAC80211_RC_MINSTREL is not set' "$out/kernel-out/.config"
grep -qx 'CONFIG_DEBUG_INFO_BTF_MODULES=y' "$out/kernel-out/.config"
make -j"${JOBS:-8}" -C "$kernel" O="$out/kernel-out" ARCH=arm64 LLVM=1 \
    KBUILD_GENDWARFKSYMS_STABLE=1 M="$out/net/mac80211" \
    KBUILD_EXTRA_SYMBOLS="$providers" modules > "$out/build.log" 2>&1
echo "Offline candidate $out/net/mac80211/mac80211.ko"
