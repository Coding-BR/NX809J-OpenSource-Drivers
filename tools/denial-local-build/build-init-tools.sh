#!/usr/bin/env bash
# Build the two early-userspace tools from source for ARM64.
set -euo pipefail
cd /sources
echo '3311dff32e746499f4df0d5df04d7eb396382d7e108bb9250e7b519b837043a4  busybox-1.37.0.tar.bz2' | sha256sum -c -
test "$(git -c safe.directory=/sources/dropbear -C dropbear rev-parse HEAD)" = c83774d6d8271172def0d430af521b4605133e0d
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
tar -xjf busybox-1.37.0.tar.bz2 -C "$work"
cp -a dropbear "$work/dropbear"
cd "$work/busybox-1.37.0"
make defconfig
sed -i -e 's/^# CONFIG_STATIC is not set$/CONFIG_STATIC=y/' \
    -e 's/^CONFIG_SHA1_HWACCEL=y$/# CONFIG_SHA1_HWACCEL is not set/' \
    -e 's/^CONFIG_SHA256_HWACCEL=y$/# CONFIG_SHA256_HWACCEL is not set/' \
    -e 's/^CONFIG_TC=y$/# CONFIG_TC is not set/' .config
make oldconfig </dev/null >/dev/null
make -j4 CROSS_COMPILE=aarch64-linux-gnu-
mkdir -p /built/image/initramfs-bin
install -m 755 "$work/busybox-1.37.0/busybox" /built/image/initramfs-bin/busybox
cd "$work/dropbear"
# The rescue uses public keys. The cross sysroot has no crypt() library.
printf '#define DROPBEAR_SVR_PASSWORD_AUTH 0\n' > localoptions.h
CC=aarch64-linux-gnu-gcc ./configure --host=aarch64-linux-gnu --enable-static --disable-zlib
make -j4 PROGRAMS='dropbear dbclient dropbearkey scp' MULTI=1
install -m 755 dropbearmulti /built/image/initramfs-bin/dropbearmulti
file /built/image/initramfs-bin/*
sha256sum /built/image/initramfs-bin/* > /built/SHA256SUMS
