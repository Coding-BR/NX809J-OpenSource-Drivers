#!/system/bin/sh
# Authorized NX809J recovery only. No reboot. Stay in TWRP if any check fails.
set -eu
D=/tmp/nx809j-soc-fan-7ac83726
V=/dev/block/mapper/vendor_dlkm_a
B=/dev/block/by-name/vbmeta_a
OLDV=29c343eb00f1fbebabe37eb4f67d88cb1f7d2d4f2e750e18a42762de925a7640
OLDB=9be2e5738d7a5a530417dc81c162d78156fc043256948f06e86ee37ae4e067ed
NEWV=5ce84a252e1c674734a66062a9ce4fcb8c5f685f4486a538aa46ba475d35cb63
NEWB=a0c13887c1f1a678244215e48f8148a4267daa9adacca57597a4394029470900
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
