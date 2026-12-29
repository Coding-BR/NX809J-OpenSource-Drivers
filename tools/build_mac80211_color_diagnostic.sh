#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Offline diagnostic only. Reversing the upstream fix can reintroduce a lock bug.
set -euo pipefail
if [[ $# != 5 ]]; then
    echo "Usage: $0 KERNEL_SOURCE PREPARED_KERNEL_OUT CLANG_BIN CFG_PROVIDER_SYMVERS NEW_OUTPUT" >&2
    exit 2
fi
root=$(cd "$(dirname "$0")/.." && pwd)
kernel=$(realpath "$1")
kernel_out=$(realpath "$2")
clang_bin=$(realpath "$3")
providers=$(realpath "$4")
patch_file="$root/references/nx809j-wireless-stack/color-collision-upstream.patch"
echo "30d437cf5bc662a889c9cde711d762854860917c4ad70e6ee94e352c17938632  $patch_file" | sha256sum --check --status
python3 - "$root/references/nx809j-wireless-stack/sources.json" "$kernel" <<'PY'
import hashlib, json, sys
from pathlib import Path
for entry in json.loads(Path(sys.argv[1]).read_text())["files"]:
    if entry["path"].startswith("net/mac80211/"):
        if hashlib.sha256((Path(sys.argv[2]) / entry["path"]).read_bytes()).hexdigest() != entry["sha256"]:
            raise SystemExit("Source mismatch " + entry["path"])
PY
mkdir "$5"
out=$(realpath "$5")
mkdir "$out/net"
cp -a "$kernel/net/mac80211" "$out/net/"
patch --reverse --fuzz=0 -p1 -d "$out" < "$patch_file"
export PATH="$clang_bin:$PATH"
make -j"${JOBS:-8}" -C "$kernel" O="$kernel_out" ARCH=arm64 LLVM=1 \
    KBUILD_GENDWARFKSYMS_STABLE=1 M="$out/net/mac80211" \
    KBUILD_EXTRA_SYMBOLS="$providers" modules > "$out/build.log" 2>&1
echo "Offline diagnostic only: $out/net/mac80211/mac80211.ko"
