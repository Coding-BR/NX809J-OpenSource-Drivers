#!/usr/bin/env bash
# Assemble an offline Linux-only Fedora image without mounting host devices.
set -euo pipefail
test "$(uname -m)" = aarch64
test "$(id -u)" = 0
test -f /work/local-repo/repodata/repomd.xml
base=/work/fedora-build
root=$base/root
test ! -e "$base" || { echo "Build directory exists; inspect it first." >&2; exit 1; }
mkdir -p "$root"/{etc/kernel,etc/nx809j,boot} /work/logs /work/private-inputs
if [ -n "${DNF_CACHE_SEED:-}" ] && [ -d "$DNF_CACHE_SEED" ]; then
  mkdir -p "$root/var/cache"
  cp -a "$DNF_CACHE_SEED" "$root/var/cache/libdnf5"
fi
exec > >(tee /work/logs/fedora-build.log) 2>&1
trap 'status=$?; echo "$status" > /work/logs/fedora-build.status' EXIT
cat > "$root/etc/kernel/install.conf" <<'EOF'
layout=bls
initrd_generator=none
EOF
sed -n 's/^options *//p' /work/project/fedora/rpm/nx809j.conf > "$root/etc/kernel/cmdline"
echo ' nx809j.partlabel=userdata' >> "$root/etc/kernel/cmdline"
echo qcom/kaanapali-nubia-nx809j.dtb > "$root/etc/kernel/devicetree"
echo nx809j > "$root/etc/kernel/entry-token"
echo 'Linux-only' > "$root/etc/nx809j/single-boot"
packages=(fedora-release fedora-repos dnf5 rpm bash coreutils shadow-utils passwd
  sudo nano less which kbd util-linux iproute iputils procps-ng glibc-langpack-en
  systemd systemd-udev systemd-pam systemd-resolved systemd-boot-unsigned
  NetworkManager NetworkManager-wifi wpa_supplicant openssh-server openssh-clients
  dosfstools e2fsprogs linux-nx809j nx809j-device larks-nx809j larks-phone-nx809j
  larks-apps-nx809j nx809j-voicegen xdg-user-dirs kitty firefox iris-vaapi
  mesa-dri-drivers mesa-vulkan-drivers pipewire pipewire-pulseaudio pipewire-alsa
  wireplumber alsa-utils bluez power-profiles-daemon upower)
dnf -y --refresh --installroot="$root" --releasever=45 --use-host-config \
  --setopt=install_weak_deps=False \
  --repofrompath=nx-local-v2,file:///work/local-repo --setopt=nx-local-v2.gpgcheck=0 --setopt=nx-local-v2.priority=1 \
  --repofrompath=nx-upstream,https://download.copr.fedorainfracloud.org/results/reixo/nx809j/fedora-45-aarch64/ \
  --setopt=nx-upstream.gpgcheck=1 \
  --setopt=nx-upstream.gpgkey=https://download.copr.fedorainfracloud.org/results/reixo/nx809j/pubkey.gpg \
  --setopt=nx-upstream.excludepkgs=linux-nx809j,nx809j-device \
  install "${packages[@]}"
echo "Fedora rootfs packages installed. Run finalize-fedora.sh on the native build host next."
