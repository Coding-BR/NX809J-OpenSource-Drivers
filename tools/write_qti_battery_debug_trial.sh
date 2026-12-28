#!/system/bin/sh
# Authorized NX809J trial only. No reboot. Restore the verified pair on write failure.
set -eu
D=/tmp/nx809j-qti-battery-debug-44c43949
V=/dev/block/mapper/vendor_dlkm_a
B=/dev/block/by-name/vbmeta_a
OLDV=ec73c13d3cece861be8d212bae5beb90f756cd3f650f6e2b1af6a8697f8c9cd9
OLDB=40bee943ea9b2f0d6f9ad3e2916e209a3235a1ba652a22761964820a11cdf35f
NEWV=40c4f1e69a2c04f49ff211f87fe5ad11898d73cfc9a6be24a23b7f4ca2b2f90a
NEWB=80ec1334ace1affc214eff4bf1187e81b7dad67d1efdfa5b6a6dfd90483e78f4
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
