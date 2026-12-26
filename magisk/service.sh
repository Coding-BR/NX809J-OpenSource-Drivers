#!/system/bin/sh
cd "${0%/*}" || exit 1
umask 077
exec >status.log 2>&1
set -ex
n=nx809j_imem_probe
[ "$(getprop ro.product.model)" = NX809J ]
[ "$(uname -r)" = 6.12.23-android16-5-gf1bdb13583da-ab13761046-4k ]
i=0
while [ "$(getprop sys.boot_completed)" != 1 ]; do
  [ "$i" -lt 90 ] || exit 1
  sleep 2
  i=$((i+1))
done
[ ! -e disable ] && [ ! -e remove ] || exit 0
[ -d /sys/module/zte_imem_info ]
[ ! -e /sys/module/$n ]
[ ! -e /proc/$n ]
[ "$(sha256sum "$n.ko" | cut -d' ' -f1)" = b228d141b6ab4f7f081ca31b29e2c172c9fb3137300f6b0a02a9ecb977f422b0 ]
mkdir pending
sync
/system/bin/insmod "$PWD/$n.ko"
if [ -s /sys/module/$n/notes/.note.gnu.build-id ] || [ -r /sys/module/$n/notes/.note.gnu.build-id ]; then
  board=$(cat /proc/vendor_imem/board_id)
  ram=$(cat /proc/vendor_imem/ddr_id)
  if [ -n "$board" ] && [ -n "$ram" ] && [ "$board" = "$(cat /proc/$n/board_id)" ] && [ "$ram" = "$(cat /proc/$n/ddr_id)" ]; then
    rmdir pending
    echo OK
    exit 0
  fi
fi
/system/bin/rmmod "$n"
exit 1
