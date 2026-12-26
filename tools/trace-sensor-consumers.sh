#!/system/bin/sh
set -eu
T=/sys/kernel/tracing
G=nx809j_audit
I=$T/instances/$G
[ ! -e "$I" ] && [ ! -e "$T/events/$G" ] || exit 1
mkdir "$I"
created=""
cleanup() {
  echo 0 > "$I/tracing_on" 2>/dev/null || true
  if [ -e "$I/events/$G/enable" ]; then echo 0 > "$I/events/$G/enable" || true; fi
  for e in $created; do echo "-:$G/$e" >> "$T/kprobe_events" || true; done
  rmdir "$I" || true
}
trap cleanup EXIT
echo 0 > "$I/tracing_on"
for sensor in accel gyro; do
 for field in enable x y z; do
  for op in show store; do
   fn=${sensor}_${field}
   [ "$field" = enable ] || fn=${fn}_axial
   e=${fn}_$op
   echo "p:$G/$e zte_sensor_sensitivity:${fn}_$op" >> "$T/kprobe_events"
   created="$e $created"
  done
 done
done
echo 1 > "$I/events/$G/enable"
echo 1 > "$I/tracing_on"
cat /sys/class/sensors_sensitivity/accel/accel_x > /dev/null
sleep 90
echo 0 > "$I/tracing_on"
cat "$I/trace"
