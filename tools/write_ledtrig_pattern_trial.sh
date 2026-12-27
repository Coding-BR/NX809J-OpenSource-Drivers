#!/system/bin/sh
set -eu
D=/tmp/nx809j-ledtrig-pattern-trial-3b7569c
V=/dev/block/mapper/vendor_dlkm_a
B=/dev/block/by-name/vbmeta_a
OLDV=373f17536ebc7c3fa6d43cef4a232771f88c699f909b14b3938331259f3c00e8
OLDB=dfc953bc1cac73a1638b2ec6bdb911647fa5f21da984550e029b8762cfb5d3fc
NEWV=5dbd05afeab20e75f483b2e327485edaa2d05ce02c035686c486cef6c1c00ad2
NEWB=cf7064de9d8dd33a6daf338054d3fa8ab384f10db1cf284df455df1d124a4560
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
trap 'finish $?' EXIT
trap 'exit 1' HUP INT TERM
[ "$(getprop ro.twrp.version)" = 3.7.1_16-ZTE-SM88XX ]
[ "$(getprop ro.boot.slot_suffix)" = _a ]
[ "$(readlink -f "$V")" = /dev/block/dm-6 ]
[ "$(readlink -f "$B")" = /dev/block/sde15 ]
[ "$(blockdev --getsize64 "$V")" = 27422720 ]
[ "$(blockdev --getsize64 "$B")" = 65536 ]
[ "$(blockdev --getro "$V")" = 0 ]
[ "$(blockdev --getro "$B")" = 0 ]
for block in dm-6 sde15; do
 dev=$(cat "/sys/class/block/$block/dev")
 if grep -F " $dev " /proc/self/mountinfo >/dev/null; then
  echo "TRIAL: target mounted"; exit 1
 fi
done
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
