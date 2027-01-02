#!/system/bin/sh
# SPDX-License-Identifier: GPL-2.0-only
# Run only in TWRP after specific authorization. Never reboots.
set -eu
mode=${1:-}
case "$mode" in
  --preflight|--authorized-scmi-write|--authorized-scmi-restore) ;;
  *) echo "Specify preflight or an authorized operation" >&2; exit 2;;
esac
D=$(dirname "$0")
V=/dev/block/by-name/vendor_boot_a
B=/dev/block/by-name/vbmeta_a
OLDV=51e0280a7cea550178ba96e1081249ebaee467a718377b51d3c0fdffa0e6fd26
OLDB=cf2326dfa97f8f3b5255c895b250ef91d7bbf20b4e9b69947e010422d1bfcbfd
NEWV=ecc2b9406abe666a0afcb3f5f4e531c527fd392057aa7d9841c1270e873adb70
NEWB=4818ef7a1dffc725d00011ab2f609b062acc81ad4a14c0c7ca2840d04a994de6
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
   echo "SCMI: target or holder mounted: $block" >&2; return 1
  fi
 done
 for holder in /sys/class/block/"$block"/holders/*; do
  [ -e "$holder" ] || continue
  check_unmounted "$(basename "$holder")" || return 1
 done
}
restore_pair() {
 echo "SCMI: restoring previous pair"
 dd if="$D/recovery-vendor_boot.img" of="$V" bs=1048576 conv=fsync &&
 dd if="$D/recovery-vbmeta.img" of="$B" bs=65536 conv=fsync &&
 sync && checkhash "$V" "$OLDV" && checkhash "$B" "$OLDB"
}
finish() {
 rc=$1
 trap - EXIT HUP INT TERM
 if [ "$rc" -ne 0 ] && [ "$changed" -eq 1 ]; then
  if restore_pair; then echo "SCMI: rollback verified"; else echo "SCMI: ROLLBACK FAILED - STAY IN TWRP" >&2; fi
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
if [ "$mode" = --authorized-scmi-restore ]; then
 # Interrupted writes can leave an unknown partition hash.
 restore_pair
 trap - EXIT
 echo "SCMI: previous pair verified"
 exit 0
fi
[ "$(wc -c < "$D/test-vendor_boot.img")" -eq 100663296 ]
[ "$(wc -c < "$D/test-vbmeta.img")" -eq 65536 ]
checkhash "$D/test-vendor_boot.img" "$NEWV"
checkhash "$D/test-vbmeta.img" "$NEWB"
checkhash "$V" "$OLDV"
checkhash "$B" "$OLDB"
echo "SCMI: TWRP, targets, backups and trial images verified"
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
echo "SCMI: both partition hashes verified"
