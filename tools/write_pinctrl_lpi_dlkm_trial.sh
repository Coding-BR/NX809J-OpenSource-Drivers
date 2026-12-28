#!/system/bin/sh
# Authorized NX809J trial only. No reboot. Restore the verified pair on write failure.
set -eu
D=/tmp/nx809j-pinctrl_lpi_dlkm-bc8643bc
V=/dev/block/mapper/vendor_dlkm_a
B=/dev/block/by-name/vbmeta_a
OLDV=d18d96b767a81315e10e856a7df2fce04a1fbc5956a81ce05fa812b04871d220
OLDB=c32a3c6f07ce25c9ba4eeac9947d7d7ce983914c071c003c4b55c7ac31740249
NEWV=7f906b6a9b14c774892a0dd47eb852fb3935fad8c979367cba5c574a82e92ab7
NEWB=dcfda4aaa74eb67cc25f2af7c03a18109440029be03c36dec3fc6f2696f7e684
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
