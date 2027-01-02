#!/usr/bin/env bash
# Populate a Linux volume with the exact upstream revisions used by this build.
set -euo pipefail
mkdir -p /src
fetch_source() {
    local name=$1 url=$2 revision=$3 destination="/src/$1"
    if [ -e "$destination" ]; then
        test "$(git -c "safe.directory=$destination" -C "$destination" rev-parse HEAD)" = "$revision"
        return
    fi
    git init -q "$destination"
    git -C "$destination" remote add origin "$url"
    git -C "$destination" fetch --depth 1 origin "$revision"
    git -C "$destination" checkout -q --detach FETCH_HEAD
    test "$(git -C "$destination" rev-parse HEAD)" = "$revision"
}
fetch_source linux-perpetua https://github.com/denialwm/linux-perpetua.git 75caa529bfc2369362f183344b711a365db77f79
fetch_source phonewave https://github.com/denialwm/phonewave.git aeb9c81acb7d5fe6b50bfc3d891ed1e4b701aa92
fetch_source denial https://github.com/denialwm/denial.git 10582c954f4025bbae164c732341d9b74b85cf9d
