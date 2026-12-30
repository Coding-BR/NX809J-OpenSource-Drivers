#!/system/bin/sh
# Authorized NX809J recovery only. No reboot. Stay in TWRP if any check fails.
set -eu
D=/tmp/nx809j-pm8941-pwrkey-bae39b36
V=/dev/block/mapper/vendor_dlkm_a
B=/dev/block/by-name/vbmeta_a
OLDV=0a23263ab2f4c5934944f4ab953ef73986f3d845aa9b836c26bec8bfaab1a90f
OLDB=c1d8764ed7464d5bcb42222d84b6a027bf2486b4ef09f81cb01468b8cf214f82
NEWV=d49bfd56675c5257b62a638ebc879c3e19e498139ef28658949688a5776f3801
NEWB=426d7db99c2c7b0789c9a2c6e473731b380dd0b54782a98ba33468ea79238961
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
