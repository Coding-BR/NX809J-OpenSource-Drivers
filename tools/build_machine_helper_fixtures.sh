#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
set -euo pipefail
if [[ $# != 2 ]]; then
    echo "Usage: $0 /path/to/clang /output/directory" >&2
    exit 2
fi
clang_path=$(realpath "$1")
output_dir=$(realpath -m "$2")
root_dir=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p "$output_dir"
cd "$root_dir"
flags=(--target=aarch64-linux-gnu -O2 -ffreestanding -fno-builtin
       -fno-pic -fno-pie -fno-stack-protector -mbranch-protection=none)
for fixture in machine_index_fixture machine_card_fixture; do
    "$clang_path" "${flags[@]}" -c "tools/fixtures/$fixture.c" -o "$output_dir/$fixture.o"
done
