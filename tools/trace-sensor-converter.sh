#!/system/bin/sh
# Read-only observation of the NX809J build identified in the investigation.
set -eu
LIB=/system/lib64/libsensorservice.so
EXPECTED=0bbda872d2daae524dc2f043e594d9b16f854c3098d3724ebe825d4f7b34d0b9
[ "$(sha256sum "$LIB" | cut -d ' ' -f 1)" = "$EXPECTED" ] || {
    echo "Library hash differs; recheck the probe offset." >&2
    exit 1
}
T=/sys/kernel/tracing
G=nx809j_convert_audit
I=$T/instances/$G
[ ! -e "$I" ] && [ ! -e "$T/events/$G" ] || exit 1
mkdir "$I"
created=0
cleanup() {
    echo 0 > "$I/tracing_on" 2>/dev/null || true
    [ ! -e "$I/events/$G/convert/enable" ] || echo 0 > "$I/events/$G/convert/enable" || true
    [ "$created" = 0 ] || echo "-:$G/convert" >> "$T/uprobe_events" || true
    rmdir "$I" || true
}
trap cleanup EXIT
trap 'exit 1' HUP INT TERM
echo 0 > "$I/tracing_on"
echo "p:$G/convert $LIB:0x5c6bc enabled=+0(%x2):u8 sensor_type=+12(%x0):s32 gain_x=+4(%x2):s32 gain_y=+8(%x2):s32" >> "$T/uprobe_events"
created=1
echo 'enabled == 1 && sensor_type == 4' > "$I/events/$G/convert/filter"
echo 1 > "$I/events/$G/convert/enable"
echo 1 > "$I/tracing_on"
sleep 15
echo 0 > "$I/tracing_on"
cat "$I/trace"
