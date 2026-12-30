#!/system/bin/sh
# Authorized NX809J recovery only. No reboot. Stay in TWRP if any check fails.
set -eu
D=/tmp/nx809j-nubia-hw-3fe9ff84
V=/dev/block/mapper/vendor_dlkm_a
B=/dev/block/by-name/vbmeta_a
OLDV=91b56f9c74566be08923eaf5e2ecfb36beb38329c943fb59f4aff313d8a76c08
OLDB=f28447770018213deb8b8787c534f338c62606f9b8c815cf3013f814e4e2506b
NEWV=3f75ea467b657f6df32d658fea449fc1156b7a4f14b39efe222e020565365af9
NEWB=21f564710d9ab15950fa8cc89d0a17c8994e2203fa6e1094b6e6a6c608d77cc1
changed=0
checkhash() {
 actual=$(sha256sum "$1") || return 1
 [ "${actual%% *}" = "$2" ]
}
check_unmounted() {
 block=$1
 dev=$(cat "/sys/class/block/$block/dev")
 for mounts in /proc/self/mountinfo /proc/1/mountinfo; do
  if grep -F " $dev " "$mounts" >/dev/null; then
   echo "TRIAL: target or holder mounted: $block"; return 1
  fi
 done
 for holder in /sys/class/block/"$block"/holders/*; do
  [ -e "$holder" ] || continue
  check_unmounted "$(basename "$holder")" || return 1
 done
}
trap 'echo "RECOVERY: failed; stay in TWRP" >&2' EXIT
trap 'exit 1' HUP INT TERM
[ "$(getprop ro.twrp.version)" = 3.7.1_16-ZTE-SM88XX ]
[ "$(getprop ro.boot.slot_suffix)" = _a ]
case "$(getprop ro.boot.snapshot_merge_status)" in ""|none) ;; *) echo "TRIAL: snapshot state unsafe"; exit 1;; esac
VDEV=$(basename "$(readlink -f "$V")")
BDEV=$(basename "$(readlink -f "$B")")
[ "$(cat "/sys/class/block/$VDEV/dm/name")" = vendor_dlkm_a ]
grep -qx 'PARTNAME=vbmeta_a' "/sys/class/block/$BDEV/uevent"
[ "$(blockdev --getsize64 "$V")" = 27422720 ]
[ "$(blockdev --getsize64 "$B")" = 65536 ]
[ "$(blockdev --getro "$V")" = 0 ]
[ "$(blockdev --getro "$B")" = 0 ]
check_unmounted "$VDEV"
check_unmounted "$BDEV"
[ "$(wc -c < "$D/recovery-vendor_dlkm.img")" -eq 27422720 ]
[ "$(wc -c < "$D/recovery-vbmeta.img")" -eq 65536 ]
checkhash "$V" "$NEWV"
checkhash "$B" "$NEWB"
checkhash "$D/recovery-vendor_dlkm.img" "$OLDV"
checkhash "$D/recovery-vbmeta.img" "$OLDB"
echo "RECOVERY: prerequisites verified"
dd if="$D/recovery-vendor_dlkm.img" of="$V" bs=1048576 conv=fsync
dd if="$D/recovery-vbmeta.img" of="$B" bs=65536 conv=fsync
sync
checkhash "$V" "$OLDV"
checkhash "$B" "$OLDB"
trap - EXIT
echo "RECOVERY: previous pair verified"
