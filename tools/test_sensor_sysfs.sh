#!/system/bin/sh
# Temporary writes to known default sensor settings. Restores defaults on exit.
# Run as root on the NX809J only when changing calibration temporarily is acceptable.
set -eu
base=/sys/class/sensors_sensitivity
[ "$(id -u)" = 0 ]
for sensor in accel gyro; do
  prefix="$base/$sensor/$sensor"
  [ "$(cat "$prefix"_enable)" = 0 ]
  for axis in x y z; do
    [ "$(cat "$prefix"_"$axis")" = 100 ]
  done
done
restore_values() {
  set +e
  for sensor in accel gyro; do
    prefix="$base/$sensor/$sensor"
    printf '%s\n' 0 > "$prefix"_enable
    for axis in x y z; do
      printf '%s\n' 100 > "$prefix"_"$axis"
    done
  done
}
trap restore_values EXIT
trap 'exit 1' HUP INT TERM
for sensor in accel gyro; do
  prefix="$base/$sensor/$sensor"
  for axis in x y z; do
    path="$prefix"_"$axis"
    printf '%s\n' 150 > "$path"
    [ "$(cat "$path")" = 150 ]
    if (printf '%s\n' 201 > "$path") 2>/dev/null; then echo "Unexpected acceptance"; exit 1; fi
    if (printf '%s\n' -1 > "$path") 2>/dev/null; then echo "Unexpected acceptance"; exit 1; fi
    [ "$(cat "$path")" = 150 ]
    printf '%s\n' 100 > "$path"
    echo "PASS $sensor $axis"
  done
  path="$prefix"_enable
  printf '%s\n' 1 > "$path"
  [ "$(cat "$path")" = 1 ]
  if (printf '%s\n' 2 > "$path") 2>/dev/null; then echo "Unexpected acceptance"; exit 1; fi
  printf '%s\n' 0 > "$path"
  echo "PASS $sensor enable"
done
echo "FULL_SYSFS_TEST_PASS"
