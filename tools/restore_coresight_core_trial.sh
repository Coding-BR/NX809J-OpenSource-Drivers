#!/system/bin/sh
# Authorized NX809J recovery only. No reboot. Stay in TWRP if a check fails.
set -eu
D=/tmp/nx809j-coresight-core-f99bf60c
V=/dev/block/mapper/vendor_dlkm_a
B=/dev/block/by-name/vbmeta_a
OLDV=8a7a1f155092e6136a35f2bb7fe90c0995c93d34ea03c2baec9e0ef9dbc0292b
OLDB=145e94d6097e79f45ba9fa5749608a1a8bbdb26d8c026399e9c92cb2860f4afd
NEWV=419b0edbdba8e73bf75738f4d4943732ef058197a3aa8c69398d07c71c6ed813
NEWB=d330993516ee865f8fbd1f0df5719c5610a68be6c9ea36ad33e2311bf7347c08
checkhash() {
 actual=$(sha256sum "$1") || return 1
 [ "${actual%% *}" = "$2" ]
}
check_known() {
 actual=$(sha256sum "$1") || return 1
 actual=${actual%% *}
 [ "$actual" = "$2" ] || [ "$actual" = "$3" ]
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
[ "$(wc -c < "$D/test-vendor_dlkm.img")" -eq 27422720 ]
[ "$(wc -c < "$D/recovery-vendor_dlkm.img")" -eq 27422720 ]
[ "$(wc -c < "$D/test-vbmeta.img")" -eq 65536 ]
[ "$(wc -c < "$D/recovery-vbmeta.img")" -eq 65536 ]
check_known "$V" "$OLDV" "$NEWV"
check_known "$B" "$OLDB" "$NEWB"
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
