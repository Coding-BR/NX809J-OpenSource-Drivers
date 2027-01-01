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
    p.add_argument('--prior-candidate-report', type=Path,
                   help='Prior candidate JSON with build ID and signed file hash')
    p.add_argument('--vendor-file', help='Exact .ko basename in vendor_dlkm')
    a = p.parse_args()
    if bool(a.prior_candidate_report) != bool(a.vendor_file):
        p.error('Provide both prior candidate report and vendor file')
    if a.vendor_file and not re.fullmatch(r'[A-Za-z0-9_-]+\.ko', a.vendor_file):
        p.error('Invalid vendor module basename')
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
    stock_sha = hashlib.sha256(a.stock.read_bytes()).hexdigest()
    match = active and ids[0].lower() == note[16:].hex()
    result = {'module': a.module, 'active': active, 'stock_build_id': ids[0].lower(),
              'live_build_id': note[16:].hex(), 'identity_match': match,
              'stock_sha256': stock_sha, 'device_writes': False,
              'scope': 'Build ID note identity only, not live memory or functionality.'}
    prior_match = False
    if a.prior_candidate_report:
        prior = json.loads(a.prior_candidate_report.read_text())
        if prior.get('stock_sha256') != stock_sha:
            raise SystemExit('Prior candidate report does not refer to the supplied stock')
        output = adb('shell', 'sha256sum', '/vendor_dlkm/lib/modules/' + a.vendor_file).decode()
        found = re.match(r'([0-9a-f]{64})\s', output)
        if not found:
            raise SystemExit('Could not read vendor_dlkm module hash')
        prior_match = (active and prior.get('candidate_build_id') == note[16:].hex()
                       and prior.get('candidate_signed_sha256') == found.group(1))
        result['prior_candidate'] = {'build_id': prior.get('candidate_build_id'),
                                     'vendor_file_sha256': found.group(1),
                                     'signed_file_hash_match':
                                         prior.get('candidate_signed_sha256') == found.group(1),
                                     'live_and_file_match': prior_match}
    print(json.dumps(result, indent=2))
    return 0 if match or prior_match else 1


if __name__ == '__main__':
    raise SystemExit(main())
