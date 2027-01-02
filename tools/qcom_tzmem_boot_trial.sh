#!/system/bin/sh
# SPDX-License-Identifier: GPL-2.0-only
# Run only in TWRP after specific authorization. Never reboots.
set -eu
mode=${1:-}
case "$mode" in
  --preflight|--authorized-qcom-tzmem-write|--authorized-qcom-tzmem-restore) ;;
  *) echo "Specify preflight or an authorized operation" >&2; exit 2;;
esac
D=$(dirname "$0")
V=/dev/block/by-name/vendor_boot_a
B=/dev/block/by-name/vbmeta_a
OLDV=064dd96578f04ef0a1922ab34c1696115d9807560657c8e6494f933fbeeef5c8
OLDB=9d87d56f298cb7fecf7c73caa2dfe66b5a11c43a27954c87b9dbb99aee215105
NEWV=c5514a603a081e9988f4e78da315d57a6fa6246f5e09b6d089cbe9633ccbb36b
NEWB=10355dbe8ff5a3e601714ae33a9756138cea0675e97d5bc58b9308d563d25b92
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
   echo "QCOM_TZMEM: target or holder mounted: $block" >&2; return 1
  fi
 done
 for holder in /sys/class/block/"$block"/holders/*; do
  [ -e "$holder" ] || continue
  check_unmounted "$(basename "$holder")" || return 1
 done
}
restore_pair() {
 echo "QCOM_TZMEM: restoring previous pair"
 dd if="$D/recovery-vendor_boot.img" of="$V" bs=1048576 conv=fsync &&
 dd if="$D/recovery-vbmeta.img" of="$B" bs=65536 conv=fsync &&
 sync && checkhash "$V" "$OLDV" && checkhash "$B" "$OLDB"
}
finish() {
 rc=$1
 trap - EXIT HUP INT TERM
 if [ "$rc" -ne 0 ] && [ "$changed" -eq 1 ]; then
  if restore_pair; then echo "QCOM_TZMEM: rollback verified"; else echo "QCOM_TZMEM: ROLLBACK FAILED - STAY IN TWRP" >&2; fi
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
if [ "$mode" = --authorized-qcom-tzmem-restore ]; then
 # Interrupted writes can leave an unknown partition hash.
 restore_pair
 trap - EXIT
 echo "QCOM_TZMEM: previous pair verified"
 exit 0
fi
[ "$(wc -c < "$D/test-vendor_boot.img")" -eq 100663296 ]
[ "$(wc -c < "$D/test-vbmeta.img")" -eq 65536 ]
checkhash "$D/test-vendor_boot.img" "$NEWV"
checkhash "$D/test-vbmeta.img" "$NEWB"
checkhash "$V" "$OLDV"
checkhash "$B" "$OLDB"
echo "QCOM_TZMEM: TWRP, targets, backups and trial images verified"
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
echo "QCOM_TZMEM: both partition hashes verified"
