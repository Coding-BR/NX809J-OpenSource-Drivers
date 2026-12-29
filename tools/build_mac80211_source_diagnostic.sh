#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Offline diagnostic only. Never deploy modules built with these reversions.
set -euo pipefail
if [[ $# != 5 ]]; then
    echo "Usage: $0 KERNEL_SOURCE BASELINE_OUTPUT CLANG_BIN PROVIDER_SYMVERS NEW_OUTPUT" >&2
    exit 2
fi
root=$(cd "$(dirname "$0")/.." && pwd)
kernel=$(realpath "$1")
baseline=$(realpath "$2")
clang_bin=$(realpath "$3")
providers=$(realpath "$4")
patch_dir="$root/references/nx809j-wireless-stack/diagnostic-source"
(cd "$patch_dir" && sha256sum --check --status SHA256SUMS)
mkdir "$5"
out=$(realpath "$5")
cp -a --reflink=auto "$baseline/kernel-out" "$out/kernel-out"
mkdir "$out/net"
cp -a --reflink=auto "$baseline/net/mac80211" "$out/net/mac80211"
patch --batch --reverse --fuzz=0 --reject-file=- -p1 -d "$out" < "$patch_dir/a01b1e9f9955.patch"
export PATH="$clang_bin:$PATH"
build() {
    make -j"${JOBS:-8}" -C "$kernel" O="$out/kernel-out" ARCH=arm64 LLVM=1 \
        KBUILD_GENDWARFKSYMS_STABLE=1 M="$out/net/mac80211" \
        KBUILD_EXTRA_SYMBOLS="$providers" modules > "$out/$1-build.log" 2>&1
}
build main
cp "$out/net/mac80211/mac80211.ko" "$out/main-only.ko"
python3 - "$out/net/mac80211/ieee80211_i.h" <<'PY'
from pathlib import Path
import sys
path = Path(sys.argv[1])
text = path.read_text()
field = "\tstruct wiphy_delayed_work color_collision_detect_work;\n"
if text.count(field) != 1:
    raise SystemExit("Unexpected color work layout")
path.write_text(text.replace(field, field + "\tu8 diagnostic_layout_padding[32];\n"))
PY
build main-padding
cp "$out/net/mac80211/mac80211.ko" "$out/main-padding.ko"
patch --batch --reverse --fuzz=0 --reject-file=- -p1 -d "$out" < "$patch_dir/6ec6025cc666.patch"
build main-util-padding
cp "$out/net/mac80211/mac80211.ko" "$out/main-util-padding.ko"
echo "Offline diagnostics in $out. Never install them."
