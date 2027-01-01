#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare a known stock module's build ID with the read-only NX809J sysfs note."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--adb', required=True)
    p.add_argument('--module', required=True, help='Internal kernel module name')
    p.add_argument('--stock', required=True, type=Path)
    a = p.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9_]+', a.module):
        p.error('Invalid internal module name')

    def adb(*args):
        return subprocess.check_output([a.adb, *args])

    if adb('shell', 'getprop', 'ro.product.model').decode().strip() != 'NX809J':
        raise SystemExit('Expected NX809J')
    if adb('shell', 'getprop', 'sys.boot_completed').decode().strip() != '1':
        raise SystemExit('Android has not completed boot')
    rows = adb('shell', 'cat', '/proc/modules').decode().splitlines()
    active = any(row.split() and row.split()[0] == a.module and
                 len(row.split()) > 4 and row.split()[4] == 'Live' for row in rows)
    note = adb('exec-out', 'cat', f'/sys/module/{a.module}/notes/.note.gnu.build-id')
    if note[:16] != bytes.fromhex('040000001400000003000000474e5500') or len(note) != 36:
        raise SystemExit('Unexpected live GNU build ID note')
    notes = subprocess.check_output(['readelf', '-n', str(a.stock)], text=True)
    ids = re.findall(r'Build ID: ([0-9a-fA-F]+)', notes)
    if len(ids) != 1:
        raise SystemExit('Expected one stock GNU build ID')
    match = active and ids[0].lower() == note[16:].hex()
    print(json.dumps({'module': a.module, 'active': active, 'stock_build_id': ids[0].lower(),
                      'live_build_id': note[16:].hex(), 'identity_match': match,
                      'stock_sha256': hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      'device_writes': False,
                      'scope': 'Build ID note identity only, not live memory or functionality.'}, indent=2))
    return 0 if match else 1


if __name__ == '__main__':
    raise SystemExit(main())
