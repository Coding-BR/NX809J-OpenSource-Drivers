#!/system/bin/sh
# NX809J Lab boot helper v1
# Magisk late_start helper. Starts only the windowless Lab bootstrap.
umask 077
LOG=/data/adb/nx809j-lab-boot.log
exec > "$LOG" 2>&1
echo "NX809J Lab boot helper started"
i=0
while [ "$i" -lt 360 ]; do
    if [ "$(getprop sys.boot_completed)" = 1 ] &&
       [ "$(am get-started-user-state 0 2>/dev/null)" = RUNNING_UNLOCKED ]; then
        break
    fi
    i=$((i + 1))
    sleep 5
done
if [ "$i" -ge 360 ]; then
    echo "Timed out waiting for user 0 to unlock"
    exit 1
fi
is_running() {
    su -Z u:r:su:s0 -c 'dumpsys activity services dev.nx809j.lab 2>/dev/null | grep -q "isForeground=true" && grep -q "00010000.* @nx809j_lab$" /proc/net/unix'
}
i=0
while [ "$i" -lt 3 ]; do
    if is_running; then
        echo "Lab service ready"
        exit 0
    fi
    su -Z u:r:su:s0 -c 'am start --user 0 -f 0x10000000 -n dev.nx809j.lab/.StartServiceActivity > /dev/null 2>&1'
    sleep 5
    i=$((i + 1))
done
if is_running; then
    echo "Lab service ready"
    exit 0
fi
echo "Lab service did not start"
exit 1
