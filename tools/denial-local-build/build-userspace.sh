#!/usr/bin/env bash
# Run in the prepared Arch builder after prepare-userspace.sh succeeds.
set -euo pipefail
mkdir -p /work/logs /work/home /work/cache
export HOME=/work/home XDG_CACHE_HOME=/work/cache
export CARGO_HOME=/work/cargo RUSTUP_HOME=/work/rustup
export DENIAL_TARGET_ARCH=aarch64 DENIAL_ARM64_SYSROOT=/work/sysroot/aarch64
export DENIAL_BUILD_JOBS=6 DENIAL_FLUTTER_ENGINE_JOBS=6
export DENIAL_PC_BUILD_ROOT=/work/denial-build
export DENIAL_PC_DEPENDENCY_ROOT=/work/denial-dependencies
export DENIAL_FLUTTER_ENGINE_CACHE_ROOT=/work/flutter-engine
exec > >(tee /work/logs/userspace-build.log) 2>&1
trap 'status=$?; printf "%s\n" "$status" > /work/logs/userspace-build.status' EXIT
test -d "$DENIAL_ARM64_SYSROOT/usr/lib/pkgconfig"
command -v aarch64-linux-gnu-gcc
if [ ! -d /work/denial/.git ]; then
    cp -a /src/denial /work/denial
fi
git config --global --add safe.directory /work/denial
cd /work/denial
test "$(git rev-parse HEAD)" = 10582c954f4025bbae164c732341d9b74b85cf9d
rustup toolchain install 1.98.0 --profile minimal --component clippy --component rustfmt --target aarch64-unknown-linux-gnu
tools/denial-pc bootstrap
# The application build uses the upstream local-development engine path.
# The release command requires a byte-identical upstream engine checksum.
tools/denial-pc build
DENIAL_PC_BUNDLE=/work/denial/dart_shell/build/linux/arm64/release/bundle \
    tools/stage-denial-runtime
printf '\nDenial ARM64 userspace build completed.\n'
