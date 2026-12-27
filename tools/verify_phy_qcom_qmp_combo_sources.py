#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check the pinned original C and unchanged headers against their manifest."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / 'references/nx809j-phy-qcom-qmp-combo'
DRIVER = ROOT / 'drivers/phy_qcom_qmp_combo'


def main():
    rows = json.loads((REF / 'sources.json').read_text())
    for row in rows:
        path = (REF if row['file'].endswith('.c') else DRIVER) / row['file']
        data = path.read_bytes()
        blob = hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
        if hashlib.sha256(data).hexdigest() != row['sha256'] or blob != row['git_blob']:
            raise SystemExit(f'Original source differs: {path}')
    print(f'{len(rows)} pinned original source files verified')


if __name__ == '__main__':
    main()
