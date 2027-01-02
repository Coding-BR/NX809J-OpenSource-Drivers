#!/usr/bin/env bash
# Finalize the Fedora root on the native host architecture without mounting devices.
set -euo pipefail
root=/work/fedora-build/root
base=/work/fedora-build
test -f "$root/usr/lib/systemd/boot/efi/systemd-bootaa64.efi"
test ! -e "$base/userdata.raw"
mkdir -p /work/logs /work/cache /work/private-inputs "$root"/{home,dev,proc,sys,run}
exec > >(tee /work/logs/fedora-finalize.log) 2>&1
trap 'status=$?; echo "$status" > /work/logs/fedora-finalize.status' EXIT
rpm --root "$root" --dbpath /usr/lib/sysimage/rpm -q linux-nx809j nx809j-device larks-nx809j larks-phone-nx809j larks-apps-nx809j
systemd-sysusers --root="$root"
if ! grep -q '^alarm:' "$root/etc/passwd"; then
  useradd --root "$root" -m -G wheel,audio,video,input,render,dmail alarm
fi
umask 077
password_file=/work/private-inputs/fedora-initial-password.txt
if [ ! -f "$password_file" ]; then
  python3 -c 'import secrets; print(secrets.token_urlsafe(24))' > "$password_file"
fi
hash=$(openssl passwd -6 -stdin < "$password_file")
printf 'alarm:%s\n' "$hash" | chpasswd --encrypted --root "$root"
unset hash
usermod --root "$root" --lock root
umask 022
mkdir -p "$root/etc/yum.repos.d" "$root/etc/sudoers.d" "$root/etc/larks" \
  "$root/etc/systemd/system/nx809j-larks.service.d"
cat > "$root/etc/yum.repos.d/nx809j.repo" <<'EOF'
[nx809j]
name=NX809J (RedMagic 11 Pro)
baseurl=https://download.copr.fedorainfracloud.org/results/reixo/nx809j/fedora-$releasever-$basearch/
gpgcheck=1
gpgkey=https://download.copr.fedorainfracloud.org/results/reixo/nx809j/pubkey.gpg
priority=10
EOF
echo nx809j > "$root/etc/hostname"
echo LANG=en_US.UTF-8 > "$root/etc/locale.conf"
ln -sfn ../usr/share/zoneinfo/UTC "$root/etc/localtime"
ln -sfn ../run/systemd/resolve/stub-resolv.conf "$root/etc/resolv.conf"
echo 'PARTLABEL=userdata / ext4 rw,relatime,x-systemd.growfs 0 1' > "$root/etc/fstab"
printf '[Service]\nUser=alarm\nGroup=alarm\n' > "$root/etc/systemd/system/nx809j-larks.service.d/10-user.conf"
printf '%%wheel ALL=(ALL:ALL) ALL\n%%wheel ALL=(root) NOPASSWD: /usr/bin/nx809j-reboot-linux\n' > "$root/etc/sudoers.d/10-nx809j"
chmod 440 "$root/etc/sudoers.d/10-nx809j"
systemctl --root="$root" enable NetworkManager bluetooth nx809j-larks power-profiles-daemon systemd-resolved systemd-timesyncd
systemctl --root="$root" disable sshd.service dnf-makecache.timer
echo '{"targets":[{"label":"System","icon":"restart"}]}' > "$root/etc/larks/restart-targets.json"
if [ -f "$root/etc/selinux/config" ]; then sed -i 's/^SELINUX=.*/SELINUX=disabled/' "$root/etc/selinux/config"; fi
release=$(basename "$(find "$root/usr/lib/modules" -mindepth 1 -maxdepth 1 -type d -print -quit)")
test -n "$release"
test -f "$root/usr/lib/modules/$release/Image"
dtb=kaanapali-nubia-nx809j.dtb
entry_dir=$root/boot/nx809j/$release
mkdir -p "$entry_dir" "$root/boot/loader/entries" "$root/boot/EFI/BOOT" "$root/boot/EFI/systemd"
install -m 644 "$root/usr/lib/modules/$release/Image" "$entry_dir/linux"
install -m 644 "$root/usr/lib/modules/$release/dtb/qcom/$dtb" "$entry_dir/$dtb"
install -m 644 "$root/usr/lib/systemd/boot/efi/systemd-bootaa64.efi" "$root/boot/EFI/BOOT/BOOTAA64.EFI"
install -m 644 "$root/usr/lib/systemd/boot/efi/systemd-bootaa64.efi" "$root/boot/EFI/systemd/systemd-bootaa64.efi"
options=$(tr '\n' ' ' < "$root/etc/kernel/cmdline" | xargs)
cat > "$root/boot/loader/entries/nx809j-$release.conf" <<EOF
title Fedora Linux
version $release
sort-key fedora
options $options
linux /nx809j/$release/linux
devicetree /nx809j/$release/$dtb
EOF
printf 'timeout 5\nconsole-mode keep\neditor no\n' > "$root/boot/loader/loader.conf"
for d in EFI loader nx809j; do ln -sfn "boot/$d" "$root/$d"; done
: > "$root/etc/machine-id"
if [ -d "$root/var/cache/libdnf5" ]; then
  test ! -e /work/cache/dnf5-installed
  mv "$root/var/cache/libdnf5" /work/cache/dnf5-installed
fi
# The ARM emulator cannot generate a valid hwdb cache or copy skel files
# reliably. Let systemd rebuild hwdb on the phone's first boot.
if [ -f "$root/etc/udev/hwdb.bin" ] && [ "$(stat -c %s "$root/etc/udev/hwdb.bin")" -lt 4096 ]; then
  mv "$root/etc/udev/hwdb.bin" /work/cache/hwdb-invalid.bin
fi
cp -a "$root/etc/skel/." "$root/home/alarm/"
chown -R 1000:1000 "$root/home/alarm"
raw=$base/userdata.raw
truncate -s 12G "$raw"
mkfs.ext4 -q -F -b 4096 -L linux -d "$root" "$raw"
e2fsck -fn "$raw"
img2simg "$raw" "$base/userdata-UNVERIFIED.img"
python3 /scripts/verify-sparse.py "$base/userdata-UNVERIFIED.img"
sha256sum "$base/userdata-UNVERIFIED.img" > /work/logs/fedora-image.sha256
echo "Offline Linux-only image built. Physical boot remains untested."
