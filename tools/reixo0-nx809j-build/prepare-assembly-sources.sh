#!/usr/bin/env bash
# Run after prepare-sources.sh in the Linux Docker volume.
set -euo pipefail
project=/work/project
test "$(git -C "$project" rev-parse HEAD)" = 0be2ddfc1aea12bba585905bdf27cabe07d1cf54
mkdir -p "$project/tools/dl"
git -C "$project" submodule update --init --depth 1 uefi/mu-silicium-nx809j
test "$(git -C "$project/uefi/mu-silicium-nx809j" rev-parse HEAD)" = 637903a6f6fe7945de43e8c79c7c8370901467ac
checkout() {
  local dst=$1 url=$2 rev=$3
  test ! -e "$dst" || { echo "Already exists: $dst" >&2; exit 1; }
  git init -q "$dst"
  git -C "$dst" remote add origin "$url"
  git -C "$dst" fetch --depth 1 origin "$rev"
  git -C "$dst" checkout -q --detach FETCH_HEAD
  test "$(git -C "$dst" rev-parse HEAD)" = "$rev"
}
checkout "$project/tools/dl/Mu-Silicium" https://github.com/Project-Silicium/Mu-Silicium.git 64867477767c944dc39b3869a013a4ea89ccaf75
git -C "$project/tools/dl/Mu-Silicium" submodule update --init --recursive --depth 1 Common Mu_Basecore Silicium-ACPI Silicon
checkout "$project/tools/dl/infiniti-tplg" https://github.com/infiniti-mainline/audioreach-topology.git 15fd4b67df44e413e03b10226ca2d7c0c1fed0c2

checkout "$project/tools/avb" https://android.googlesource.com/platform/external/avb 761178607206f4cb2af79ed9eec52d8cbd814adb
