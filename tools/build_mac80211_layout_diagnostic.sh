#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Offline diagnostic builds only. Never deploy these layout experiments.
set -euo pipefail
if [[ $# != 5 && $# != 6 ]]; then
    echo "Usage: $0 KERNEL_SOURCE PREPARED_KERNEL_OUT CLANG_BIN MAC_PROVIDER_SYMVERS NEW_OUTPUT [--include-unsafe-chanctx-layout]" >&2
    exit 2
fi
if [[ $# == 6 && $6 != --include-unsafe-chanctx-layout ]]; then
    echo "Unknown option" >&2
    exit 2
fi
root=$(cd "$(dirname "$0")/.." && pwd)
kernel=$(realpath "$1")
clang_bin=$(realpath "$3")
providers=$(realpath "$4")
bash "$root/tools/build_mac80211_target_abi.sh" "$1" "$2" "$3" "$4" "$5"
out=$(realpath "$5")
export PATH="$clang_bin:$PATH"
module="$out/net/mac80211/mac80211.ko"
header="$out/net/mac80211/ieee80211_i.h"
cp "$module" "$out/baseline.ko"
python3 - "$header" <<'PY'
from pathlib import Path
import sys
path = Path(sys.argv[1])
text = path.read_text()
field = "\tstruct wiphy_delayed_work color_collision_detect_work;\n"
if text.count(field) != 1:
    raise SystemExit("Unexpected color work layout")
path.write_text(text.replace(field, field + "\tu8 diagnostic_layout_padding[32];\n"))
PY
build_diagnostic() {
    make -j"${JOBS:-8}" -C "$kernel" O="$out/kernel-out" ARCH=arm64 LLVM=1 \
        KBUILD_GENDWARFKSYMS_STABLE=1 M="$out/net/mac80211" \
        KBUILD_EXTRA_SYMBOLS="$providers" modules > "$out/$1-build.log" 2>&1
}
build_diagnostic padding
cp "$module" "$out/layout-only.ko"
if [[ $# == 6 ]]; then
    python3 - "$header" <<'PY'
from pathlib import Path
import sys
path = Path(sys.argv[1])
text = path.read_text()
current = ("\tbool radar_detected;\n\n"
           "\t/* MUST be last - ends in a flexible-array member. */\n"
           "\tstruct ieee80211_chanctx_conf conf;\n")
if text.count(current) != 1:
    raise SystemExit("Unexpected channel context layout")
path.write_text(text.replace(current, "\tstruct ieee80211_chanctx_conf conf;\n\n"
                                     "\tbool radar_detected;\n"))
PY
    build_diagnostic unsafe-chanctx
    cp "$module" "$out/layout-and-chanctx-unsafe.ko"
fi
echo "Diagnostic files in $out. Do not install them."
