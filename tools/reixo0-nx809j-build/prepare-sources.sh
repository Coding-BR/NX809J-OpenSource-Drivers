#!/usr/bin/env bash
set -euo pipefail
mkdir -p /work
test ! -e /work/project || { echo "Project already exists" >&2; exit 1; }
checkout() {
  local destination=$1 url=$2 revision=$3
  git init -q "$destination"
  git -C "$destination" remote add origin "$url"
  git -C "$destination" fetch --depth 1 origin "$revision"
  git -C "$destination" checkout -q --detach FETCH_HEAD
  test "$(git -C "$destination" rev-parse HEAD)" = "$revision"
}
checkout /work/project https://github.com/Reixo0/nx809j-mainline.git 0be2ddfc1aea12bba585905bdf27cabe07d1cf54
checkout /work/project/linux https://github.com/Reixo0/linux.git c41a718f829c3ed2fcb4f705010d0b721352419a
