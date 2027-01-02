#!/usr/bin/env bash
# Package the local kernel and NX809J device files for the Fedora image.
set -euo pipefail
project=/work/project
top=/work/rpm-local
test ! -e "$top"
test "$(git -c safe.directory="$project/tools/dl/infiniti-tplg" -C "$project/tools/dl/infiniti-tplg" rev-parse HEAD)" = 15fd4b67df44e413e03b10226ca2d7c0c1fed0c2
mkdir -p "$top"/{BUILD,BUILDROOT,RPMS,SOURCES,SPECS,SRPMS} /work/logs
exec > >(tee /work/logs/rpm-build.log) 2>&1
trap 'status=$?; echo "$status" > /work/logs/rpm-build.status' EXIT
cd "$project"
bash scripts/build-topology.sh
release=$(cat out/kernel/include/config/kernel.release)
stage=$(mktemp -d)
trap 'status=$?; rm -rf -- "$stage"; echo "$status" > /work/logs/rpm-build.status' EXIT
mkdir -p "$stage/kernel/lib/modules" "$stage/device"
cp out/kernel/arch/arm64/boot/Image "$stage/kernel/"
cp out/kernel/arch/arm64/boot/dts/qcom/kaanapali-nubia-nx809j.dtb "$stage/kernel/"
cp out/kernel/.config "$stage/kernel/config"
cp -a "out/modules/lib/modules/$release" "$stage/kernel/lib/modules/"
rm -f "$stage/kernel/lib/modules/$release/build" "$stage/kernel/lib/modules/$release/source"
tar -C "$stage/kernel" --owner=0 --group=0 --sort=name -czf "$top/SOURCES/kernel.tar.gz" .
cp fedora/rpm/nx809j.conf "$top/SOURCES/"
cp -a device/rootfs/usr device/rootfs/etc "$stage/device/"
install -Dm755 firmware/nx809j-firmware.sh "$stage/device/usr/libexec/nx809j-firmware-collect"
install -Dm644 device/audio/voice.toml "$stage/device/usr/share/nx809j/voice.toml"
install -Dm644 out/audio/qcom/kaanapali/Nubia-NX809J-tplg.bin "$stage/device/usr/lib/firmware/qcom/kaanapali/Nubia-NX809J-tplg.bin"
tar -C "$stage/device" --owner=0 --group=0 --sort=name -czf "$top/SOURCES/device-files.tar.gz" .
sed -e "s/^%global krel .*/%global krel $release/" \
    -e 's/^Version:.*/Version: 7.4.0~rc7/' -e 's/^Release:.*/Release: 1.local/' \
    fedora/rpm/linux-nx809j.spec > "$top/SPECS/linux-nx809j.spec"
sed -e 's/^Version:.*/Version: 20270102.1/' -e 's/^Release:.*/Release: 2.local/' \
    fedora/rpm/nx809j-device.spec > "$top/SPECS/nx809j-device.spec"
# Ubuntu's RPM database lacks Fedora filesystem ownership. Do not claim
# /usr/bin or /usr/lib with Ubuntu directory modes in the device package.
sed -i 's@/etc/sudoers.d) continue|/etc/sudoers.d|/usr/bin|/usr/lib) continue@' "$top/SPECS/nx809j-device.spec"
rpmbuild -bb --nodeps --target aarch64 --define "_topdir $top" "$top/SPECS/linux-nx809j.spec"
rpmbuild -bb --nodeps --target aarch64 --define "_topdir $top" "$top/SPECS/nx809j-device.spec"
mkdir -p /work/local-repo
find "$top/RPMS" -name '*.rpm' -exec cp -t /work/local-repo {} +
createrepo_c /work/local-repo
echo "Local kernel and device RPM repository ready."
