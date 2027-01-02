#!/usr/bin/env bash
set -euo pipefail
# Resume in the same container after its sysroot has been prepared.
if [ -f /work/logs/prepare-userspace.log ] && grep -qx 'Sysroot prepared' /work/logs/prepare-userspace.log; then
    exec bash /scripts/build-userspace.sh
fi
mkdir -p /work/logs /work/sysroot
exec > >(tee /work/logs/prepare-userspace.log) 2>&1
pacman-key --init
pacman-key --populate archlinux
pacman -Syu --needed --noconfirm base-devel git jq curl gnupg python fakeroot util-linux rustup clang lld llvm cmake ninja pkgconf unzip zip rsync file zstd xz tar which libarchive gperf aarch64-linux-gnu-gcc aarch64-linux-gnu-binutils
printf '\nCross compiler package search:\n'
pacman -Ss '^aarch64-linux-gnu-(gcc|binutils)$' || true
cd /src/denial
git config --global --add safe.directory /src/denial
printf '\nPreparing official Arch Linux ARM sysroot\n'
bash tools/alarm-sysroot update /work/sysroot/aarch64
printf '\nSysroot prepared\n'
