#!/usr/bin/env python3
"""Read-only NX809J pm_debug trial identity and registration check."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import shlex
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--adb', default='adb')
    args = parser.parse_args()
    record = json.loads((ROOT / 'validation/pm-debug-signed-trial.json').read_text())
    images = json.loads((ROOT / 'validation/pm-debug-image-preflight.json').read_text())
    script = r'''
set -e
printf 'model=%s\n' "$(getprop ro.product.model)"
printf 'slot=%s\n' "$(getprop ro.boot.slot_suffix)"
printf 'boot=%s\n' "$(getprop sys.boot_completed)"
printf 'selinux=%s\n' "$(getenforce)"
printf 'kernel=%s\n' "$(uname -r)"
printf 'module_state=%s\n' "$(awk '$1=="pm_debug" {print $5}' /proc/modules)"
printf 'smem_state=%s\n' "$(awk '$1=="smem" {print $5}' /proc/modules)"
printf 'module_sha256=%s\n' "$(sha256sum /vendor_dlkm/lib/modules/pm_debug.ko | cut -d' ' -f1)"
printf 'vendor_sha256=%s\n' "$(sha256sum /dev/block/mapper/vendor_dlkm_a | cut -d' ' -f1)"
printf 'vbmeta_sha256=%s\n' "$(sha256sum /dev/block/by-name/vbmeta_a | cut -d' ' -f1)"
printf 'platform_module=%s\n' "$(readlink /sys/bus/platform/drivers/zte_pm_debug_vendor/module || true)"
for p in /sys/module/pm_debug/parameters/*; do
 [ -f "$p" ] || continue
 printf 'param_%s=%s\n' "${p##*/}" "$(cat "$p")"
done
if log=$(dmesg 2>/dev/null); then
 printf 'related_errors=%s\n' "$(printf '%s\n' "$log" | grep -iE 'pm_debug.*(fail|error|invalid|unknown)|unknown.*pm_debug' | wc -l | tr -d ' ')"
else
 printf 'related_errors=unavailable\n'
fi
'''
    output = subprocess.check_output([args.adb, 'shell', 'su -c ' + shlex.quote(script)],
                                     text=True, timeout=60).replace('\r', '')
    values = dict(line.split('=', 1) for line in output.splitlines() if '=' in line)
    note = subprocess.check_output([args.adb, 'exec-out', 'cat',
                                    '/sys/module/pm_debug/notes/.note.gnu.build-id'], timeout=15)
    build_id = note[16:].hex() if note[:16].hex() == '040000001400000003000000474e5500' else ''
    params = {k[6:]: v for k, v in values.items() if k.startswith('param_')}
    checks = {
        'model': values.get('model') == 'NX809J', 'slot': values.get('slot') == '_a',
        'boot': values.get('boot') == '1', 'selinux': values.get('selinux') == 'Enforcing',
        'module_live': values.get('module_state') == 'Live', 'smem_live': values.get('smem_state') == 'Live',
        'module_hash': values.get('module_sha256') == record['candidate_signed_sha256'],
        'build_id': bool(build_id) and build_id == record['candidate_build_id'],
        'vendor_hash': values.get('vendor_sha256') == images['test']['vendor_dlkm.img'],
        'vbmeta_hash': values.get('vbmeta_sha256') == images['test']['vbmeta.img'],
        'platform_registered': values.get('platform_module', '').endswith('/module/pm_debug'),
        'parameters_readable': len(params) == 15 and all(re.fullmatch(r'-?\d+', v) for v in params.values()),
        'no_related_errors_in_log_snapshot': values.get('related_errors') == '0',
    }
    result = {'observed_utc': datetime.now(timezone.utc).isoformat(timespec='seconds'),
              'status': 'PASS_BOOT_AND_IDENTITY' if all(checks.values()) else 'REVIEW_REQUIRED',
              'checks': checks, 'values': {k: v for k, v in values.items() if not k.startswith('param_')},
              'build_id': build_id, 'candidate_signed_sha256': record['candidate_signed_sha256'],
              'parameter_names_read': sorted(params), 'probe_device_writes': False,
              'limitations': ['Read-only parameter checks. Suspend/resume, network hooks, concurrency and hardware behavior remain untested.',
                              'Kernel log check covers the current ring buffer only.']}
    print(json.dumps(result, indent=2, ensure_ascii=False))
    if not all(checks.values()):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
