#!/usr/bin/env bash
set -euo pipefail
mkdir -p /tools
fetch_revision() {
    git init -q "$1"
    git -C "$1" -c http.version=HTTP/1.1 fetch --depth 1 "$2" "$3"
    git -C "$1" checkout -q --detach FETCH_HEAD
}
fetch_revision /tools/avb https://android.googlesource.com/platform/external/avb 0008bdd99e5fb385dfdc1d94c84e065eed271fc9
fetch_revision /tools/mkbootimg https://android.googlesource.com/platform/system/tools/mkbootimg d2bb0af5ba6d3198a3e99529c97eda1be0b5a093
test "$(git -C /tools/avb rev-parse HEAD)" = 0008bdd99e5fb385dfdc1d94c84e065eed271fc9
test "$(git -C /tools/mkbootimg rev-parse HEAD)" = d2bb0af5ba6d3198a3e99529c97eda1be0b5a093
