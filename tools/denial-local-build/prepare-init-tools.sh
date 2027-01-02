#!/usr/bin/env bash
set -euo pipefail
mkdir -p /sources
cd /sources
if [ ! -f busybox-1.37.0.tar.bz2 ]; then
    python3 -c 'import urllib.request; urllib.request.urlretrieve("https://deb.debian.org/debian/pool/main/b/busybox/busybox_1.37.0.orig.tar.bz2", "busybox-1.37.0.tar.bz2")'
fi
echo '3311dff32e746499f4df0d5df04d7eb396382d7e108bb9250e7b519b837043a4  busybox-1.37.0.tar.bz2' | sha256sum -c -
if [ ! -d dropbear/.git ]; then
    git init -q dropbear
    git -C dropbear fetch --depth 1 https://github.com/mkj/dropbear.git c83774d6d8271172def0d430af521b4605133e0d
    git -C dropbear checkout -q --detach FETCH_HEAD
fi
test "$(git -c safe.directory=/sources/dropbear -C dropbear rev-parse HEAD)" = c83774d6d8271172def0d430af521b4605133e0d
