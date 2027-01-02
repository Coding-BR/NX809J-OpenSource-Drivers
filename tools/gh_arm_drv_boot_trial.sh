#!/system/bin/sh
# SPDX-License-Identifier: GPL-2.0-only
# Run only in TWRP after specific authorization. Never reboots.
set -eu
mode=${1:-}
case "$mode" in
  --preflight|--authorized-gh-arm-drv-write|--authorized-gh-arm-drv-restore) ;;
  *) echo "Specify preflight or an authorized operation" >&2; exit 2;;
esac
D=$(dirname "$0")
V=/dev/block/by-name/vendor_boot_a
B=/dev/block/by-name/vbmeta_a
OLDV=2f24da4a23ba5e51de38be7645a6e5f0391381d65be0b63de55bb307e8421415
OLDB=b0d9b7c040568b9d06527e0f2acefec4aa94702f86ed5d82a8e89ee3f6810da1
NEWV=16d28179689cbafe27a4dfbad1e633fccdbf1e9dc0639654f7b788ea2a8e5388
NEWB=255c76b16dc1c3080fc0e1a3c6e55f1545579ac37989c2e958fa91cb3147eb67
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
   echo "GH_ARM_DRV: target or holder mounted: $block" >&2; return 1
  fi
 done
 for holder in /sys/class/block/"$block"/holders/*; do
  [ -e "$holder" ] || continue
  check_unmounted "$(basename "$holder")" || return 1
 done
}
restore_pair() {
 echo "GH_ARM_DRV: restoring previous pair"
 dd if="$D/recovery-vendor_boot.img" of="$V" bs=1048576 conv=fsync &&
 dd if="$D/recovery-vbmeta.img" of="$B" bs=65536 conv=fsync &&
 sync && checkhash "$V" "$OLDV" && checkhash "$B" "$OLDB"
}
finish() {
 rc=$1
 trap - EXIT HUP INT TERM
 if [ "$rc" -ne 0 ] && [ "$changed" -eq 1 ]; then
  if restore_pair; then echo "GH_ARM_DRV: rollback verified"; else echo "GH_ARM_DRV: ROLLBACK FAILED - STAY IN TWRP" >&2; fi
 fi
 exit "$rc"
}
trap 'finish $?' EXIT
trap 'exit 1' HUP INT TERM
[ "$(getprop ro.twrp.version)" = 3.7.1_16-ZTE-SM88XX ]
[ "$(getprop ro.boot.slot_suffix)" = _a ]
case "$(getprop ro.boot.snapshot_merge_status)" in ""|none) ;; *) echo "Unsafe snapshot state"; exit 1;; esac
VDEV=$(basename "$(readlink -f "$V")")
BDEV=$(basename "$(readlink -f "$B")")
grep -qx 'PARTNAME=vendor_boot_a' "/sys/class/block/$VDEV/uevent"
grep -qx 'PARTNAME=vbmeta_a' "/sys/class/block/$BDEV/uevent"
[ "$(blockdev --getsize64 "$V")" = 100663296 ]
[ "$(blockdev --getsize64 "$B")" = 65536 ]
[ "$(blockdev --getro "$V")" = 0 ]
[ "$(blockdev --getro "$B")" = 0 ]
check_unmounted "$VDEV"
check_unmounted "$BDEV"
[ "$(wc -c < "$D/recovery-vendor_boot.img")" -eq 100663296 ]
[ "$(wc -c < "$D/recovery-vbmeta.img")" -eq 65536 ]
checkhash "$D/recovery-vendor_boot.img" "$OLDV"
checkhash "$D/recovery-vbmeta.img" "$OLDB"
if [ "$mode" = --authorized-gh-arm-drv-restore ]; then
 # Interrupted writes can leave an unknown partition hash.
 restore_pair
 trap - EXIT
 echo "GH_ARM_DRV: previous pair verified"
 exit 0
fi
[ "$(wc -c < "$D/test-vendor_boot.img")" -eq 100663296 ]
[ "$(wc -c < "$D/test-vbmeta.img")" -eq 65536 ]
checkhash "$D/test-vendor_boot.img" "$NEWV"
checkhash "$D/test-vbmeta.img" "$NEWB"
checkhash "$V" "$OLDV"
checkhash "$B" "$OLDB"
echo "GH_ARM_DRV: TWRP, targets, backups and trial images verified"
if [ "$mode" = --preflight ]; then
 trap - EXIT
 exit 0
fi
changed=1
dd if="$D/test-vendor_boot.img" of="$V" bs=1048576 conv=fsync
dd if="$D/test-vbmeta.img" of="$B" bs=65536 conv=fsync
sync
checkhash "$V" "$NEWV"
checkhash "$B" "$NEWB"
changed=0
trap - EXIT
echo "GH_ARM_DRV: both partition hashes verified"
