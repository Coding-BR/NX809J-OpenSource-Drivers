#!/usr/bin/env bash
# Install the pinned Android Clang in a new, caller-selected directory.
set -euo pipefail
[[ $# == 1 ]] || { echo "Provide a new destination directory" >&2; exit 1; }
dest=$(realpath -m -- "$1")
[[ ! -e "$dest" ]] || { echo "Destination already exists" >&2; exit 1; }
mkdir -p -- "$(dirname -- "$dest")"
tmp=$(mktemp -d "$dest.tmp.XXXXXX")
trap 'rm -rf -- "$tmp"' EXIT
url='https://android.googlesource.com/platform/prebuilts/clang/host/linux-x86/+archive/192fe0d378bb9cd4d4271de3e87145a1956fef40/clang-r536225.tar.gz'
curl -fLsS --retry 2 "$url" | tar -xz -C "$tmp"
printf '%s  %s\n' \
  69e6d00e8596eba85cbcf2cd87639fe3f8dbed397cba6d98a8c2def68a7a4044 "$tmp/bin/clang-19" \
  2603435cc1f030ded14648f6ad19c70fa640c9f4b53aad73a83321753571a4b5 "$tmp/bin/clang" | sha256sum -c -
"$tmp/bin/clang" --version | grep -F '12833971'
mv -T -- "$tmp" "$dest"
trap - EXIT
