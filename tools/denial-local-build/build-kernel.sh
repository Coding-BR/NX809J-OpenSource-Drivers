#!/usr/bin/env bash
set -euo pipefail

export ARCH=arm64 LLVM=1 LLVM_IAS=1
export KBUILD_BUILD_USER=denial KBUILD_BUILD_HOST=local-builder KBUILD_BUILD_VERSION=1
src=/src/linux-perpetua
obj=/out/build-nx809j
release=/out/release-nx809j
test ! -e "$release" || { echo "Release directory already exists: $release" >&2; exit 1; }
mkdir -p /out/logs "$obj" "$release/artifacts"
exec > >(tee /out/logs/kernel-build.log) 2>&1
cd "$src"
git config --global --add safe.directory "$src"
commit=$(git rev-parse HEAD)
test "$commit" = 75caa529bfc2369362f183344b711a365db77f79
export KBUILD_BUILD_TIMESTAMP="$(git show -s --format=%cD HEAD)"
printf 'Source commit: %s\n' "$commit"
clang --version | head -1
devices/config nx809j "$obj"
make O="$obj" -j"${BUILD_JOBS:-8}" Image modules dtbs
make O="$obj" modules_install INSTALL_MOD_PATH="$release/modules-root" INSTALL_MOD_STRIP=1
kernel_release=$(make -s O="$obj" kernelrelease)
cp "$obj/arch/arm64/boot/Image" "$release/artifacts/Image"
cp "$obj/.config" "$release/artifacts/kernel.config"
cp "$obj/System.map" "$release/artifacts/System.map"
cp "$obj/Module.symvers" "$release/artifacts/Module.symvers"
if [ -f "$obj/arch/arm64/boot/dts/qcom/kaanapali-nubia-nx809j.dtb" ]; then
    cp "$obj/arch/arm64/boot/dts/qcom/kaanapali-nubia-nx809j.dtb" "$release/artifacts/nx809j.dtb"
fi
find "$release/modules-root" -type f -name '*.ko*' -print0 | sort -z | xargs -0 -r sha256sum > "$release/artifacts/modules.sha256"
python3 - "$release" "$kernel_release" "$commit" <<'PY'
import hashlib, json, pathlib, sys
root = pathlib.Path(sys.argv[1])
artifacts = {}
for p in sorted((root / 'artifacts').iterdir()):
    if p.is_file():
        artifacts[str(p.relative_to(root))] = hashlib.file_digest(p.open('rb'), 'sha256').hexdigest()
(root / 'manifest.json').write_text(json.dumps({'device': 'nx809j', 'release': sys.argv[2], 'source_commit': sys.argv[3], 'artifacts_sha256': artifacts}, indent=2) + '\n')
PY
bash /scripts/finalize-release.sh "$release"
set +e
devices/check nx809j "$obj" 2>&1 | tee /out/logs/device-check.log
check_status=${PIPESTATUS[0]}
set -e
printf 'device_check_exit=%s\n' "$check_status" | tee /out/logs/device-check-status.txt
printf 'Kernel release: %s\n' "$kernel_release"
exit "$check_status"
