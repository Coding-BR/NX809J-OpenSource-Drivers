#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Read the NX809J CoreSight identity and holders without modifying the device."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import re
import shlex
import subprocess

STOCK_SHA = 'cf84d331c792244f0a90775c65700726ac685650ee30120a2196b00634957f0d'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('adb', 'stock', 'output'):
        p.add_argument('--' + name, required=True, type=Path)
    a = p.parse_args()
    if hashlib.sha256(a.stock.read_bytes()).hexdigest() != STOCK_SHA:
        p.error('Unexpected stock module')
    def shell(cmd):
        return subprocess.check_output([str(a.adb), 'shell', 'su', '-c', shlex.quote(cmd)],
                                       text=True, timeout=90).replace('\r', '').strip()
    cmds = {'model': 'getprop ro.product.model', 'kernel': 'uname -r',
            'slot': 'getprop ro.boot.slot_suffix', 'boot': 'getprop sys.boot_completed',
            'selinux': 'getenforce', 'state': 'cat /sys/module/coresight/initstate',
            'holders': 'ls /sys/module/coresight/holders',
            'file_sha256': "sha256sum /vendor_dlkm/lib/modules/coresight.ko | cut -d ' ' -f 1",
            'trace_device_count': 'ls /sys/bus/coresight/devices | wc -l'}
    values = {k: shell(cmd) for k, cmd in cmds.items()}
    note = subprocess.check_output([str(a.adb), 'exec-out', 'su', '-c',
                                    'cat /sys/module/coresight/notes/.note.gnu.build-id'], timeout=30)
    values['build_id'] = (note[16:].hex() if note[:16].hex() == '040000001400000003000000474e5500' else None)
    values['holders'] = sorted(values['holders'].splitlines())
    values['trace_device_count'] = int(values['trace_device_count'])
    m = re.search(r'Build ID:\s*([0-9a-f]+)', subprocess.check_output(
        ['readelf', '-n', str(a.stock)], text=True))
    expected = m.group(1) if m else None
    report = {'collected_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
              'read_only': True, 'values': values, 'expected_stock_build_id': expected,
              'expected_stock_sha256': STOCK_SHA, 'file_matches': values['file_sha256'] == STOCK_SHA,
              'live_build_id_matches': bool(expected) and values['build_id'] == expected,
              'hardware_tested': False}
    a.output.write_text(json.dumps(report, indent=2) + '\n')
    if not report['file_matches'] or not report['live_build_id_matches']:
        raise SystemExit('Stock identity not verified')


if __name__ == '__main__':
    main()
