#!/system/bin/sh
# Authorized NX809J recovery only. No reboot. Stay in TWRP if any check fails.
set -eu
D=/tmp/nx809j-qcacld3-v7-79dafd0c
V=/dev/block/mapper/vendor_dlkm_a
B=/dev/block/by-name/vbmeta_a
OLDV=e3057561b0af8bd4694af63821884eb06444f8dcbafe1e93214ea331b214f9c7
OLDB=15ece129f2e863e17466b9e3f0a6cced7b34efd7274bc484c4cace5c5877bc7f
NEWV=57c0f684ac874dcec058fd034f8529f6697a0a4a1143488433c49627194605ce
NEWB=7c68ab23a7ae26341656fecabb96bc56ea924a49b94f48c2d83450560897bdc4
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
