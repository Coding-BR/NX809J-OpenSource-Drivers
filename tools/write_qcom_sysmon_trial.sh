#!/system/bin/sh
# Authorized NX809J trial only. No reboot. Restore the verified pair on write failure.
set -eu
D=/tmp/nx809j-qcom-sysmon-8644701c
V=/dev/block/mapper/vendor_dlkm_a
B=/dev/block/by-name/vbmeta_a
OLDV=cef15c626d633ef8ac804fdc84afd165a08a742c691cd58835d02c444a0c128f
OLDB=afbd1371c074d3d7ecd90a8ca491f402ecf78980dbdcb2b9d6db09eb73d9b3c9
NEWV=06bc334c268400e7dc8aa4c83b6633401c983a454bb1edec35beb6cffea3eda4
NEWB=b3a91bcd471f5bb970922316651a1d306aec5987a15ab3ac7c4c2aa7818690e2
changed=0
checkhash() {
 actual=$(sha256sum "$1") || return 1
 [ "${actual%% *}" = "$2" ]
}
finish() {
 rc=$1
 trap - EXIT HUP INT TERM
 if [ "$rc" -ne 0 ] && [ "$changed" -eq 1 ]; then
  echo "TRIAL: restoring verified previous pair"
  set +e
  bad=0
  dd if="$D/recovery-vendor_dlkm.img" of="$V" bs=1048576 conv=fsync || bad=1
  dd if="$D/recovery-vbmeta.img" of="$B" bs=65536 conv=fsync || bad=1
  sync || bad=1
  checkhash "$V" "$OLDV" || bad=1
  checkhash "$B" "$OLDB" || bad=1
  if [ "$bad" -eq 0 ]; then echo "TRIAL: rollback verified"; else echo "TRIAL: ROLLBACK FAILED - STAY IN TWRP"; fi
 fi
 exit "$rc"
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
trap 'finish $?' EXIT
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
checkhash "$V" "$OLDV"
checkhash "$B" "$OLDB"
checkhash "$D/recovery-vendor_dlkm.img" "$OLDV"
checkhash "$D/recovery-vbmeta.img" "$OLDB"
checkhash "$D/test-vendor_dlkm.img" "$NEWV"
checkhash "$D/test-vbmeta.img" "$NEWB"
echo "TRIAL: preconditions verified"
changed=1
dd if="$D/test-vendor_dlkm.img" of="$V" bs=1048576 conv=fsync
dd if="$D/test-vbmeta.img" of="$B" bs=65536 conv=fsync
sync
checkhash "$V" "$NEWV"
checkhash "$B" "$NEWB"
changed=0
echo "TRIAL: both partition hashes verified"
