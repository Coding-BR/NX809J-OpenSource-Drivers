#!/system/bin/sh
cd "${0%/*}" || exit 1
umask 077
exec >status.log 2>&1
set -e
n=nx809j_sensor_probe
[ "$(getprop ro.product.model)" = NX809J ]
[ "$(uname -r)" = 6.12.23-android16-5-gf1bdb13583da-ab13761046-4k ]
i=0
while [ "$(getprop sys.boot_completed)" != 1 ]; do
  [ "$i" -lt 90 ] || exit 1
  sleep 2
  i=$((i+1))
done
[ ! -e disable ] && [ ! -e remove ] && [ ! -e pending ]
[ -d /sys/module/zte_sensor_sensitivity ]
[ ! -e /sys/module/$n ] && [ ! -e /sys/class/$n ]
[ "$(sha256sum "$n.ko" | cut -d' ' -f1)" = 835ecd4080b18b405a2a37b8dc597ddb5ea94ab866cfd8f516a2fe043841fa14 ]
mkdir pending
sync
/system/bin/insmod "$PWD/$n.ko"
for sensor in accel gyro; do
  for field in enable x y z; do
    [ -r "/sys/class/$n/nx809j_probe_$sensor/${sensor}_$field" ] || exit 1
  done
done
rmdir pending
echo OK
