#!/system/bin/sh
# Authorized NX809J trial only. No reboot. Restore the verified pair on write failure.
set -eu
D=/tmp/nx809j-coresight-tgu-f23862d5
V=/dev/block/mapper/vendor_dlkm_a
B=/dev/block/by-name/vbmeta_a
OLDV=757072fe3e50d10565e883d75388535f0d46451d8ab08f3e1d9a7c699605ff8b
OLDB=a86ea76571ac48a4734499f42013e5c3bbd7573b7ae8e55f9d4a9ce421acb20a
NEWV=8c716a72b80910cc919a00f0e444e38c96373adcb441e076fcbd6a2a12b6fab6
NEWB=9df0d1d2cfa7d0fbbb741143514450aec3b9227ca1a8ad04779d9c87debe3744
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
