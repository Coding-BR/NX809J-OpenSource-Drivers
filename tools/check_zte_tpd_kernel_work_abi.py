#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare selected kernel work and input types from an authorized vmlinux BTF file."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

EXPECTED = {
    'device': (0x390, {'parent': 0x60, 'platform_data': 0x90, 'driver_data': 0x98}),
    'platform_device': (0x3f0, {'dev': 0x10}),
    'miscdevice': (0x50, {'minor': 0, 'name': 8, 'fops': 0x10, 'parent': 0x28}),
    'mutex': (0x30, {'owner': 0, 'wait_lock': 8, 'wait_list': 0x10}),
    'completion': (0x20, {'done': 0, 'wait': 8}),
    'input_dev': (0x638, {'name': 0, 'phys': 8, 'id': 0x18, 'propbit': 0x20,
                          'evbit': 0x28, 'keybit': 0x30, 'dev': 0x230}),
    'work_struct': (0x20, {'data': 0, 'entry': 8, 'func': 0x18}),
    'timer_list': (0x28, {'entry': 0, 'expires': 0x10, 'function': 0x18, 'flags': 0x20}),
    'delayed_work': (0x68, {'work': 0, 'timer': 0x20, 'wq': 0x48, 'cpu': 0x50}),
}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--btf', type=Path, required=True)
    a = p.parse_args()
    raw = subprocess.check_output(['bpftool', 'btf', 'dump', 'file', str(a.btf), 'format', 'raw'], text=True)
    found = {}
    for name, (size, fields) in EXPECTED.items():
        blocks = re.findall(r"(?m)^\[\d+\] STRUCT '" + name + r"' size=(\d+) vlen=\d+\n((?:\t[^\n]*\n)*)", raw)
        if not blocks:
            raise SystemExit('Missing BTF definition for ' + name)
        for actual_size, block in blocks:
            offsets = {field: int(bits) // 8 for field, bits in re.findall(r"\t'([^']+)' type_id=\d+ bits_offset=(\d+)", block)}
            selected = {field: offsets.get(field) for field in fields}
            if int(actual_size) != size or selected != fields:
                raise SystemExit('Unexpected kernel ABI for ' + name + ': ' + str(selected))
        found[name] = {'size': size, 'offsets': fields, 'definitions': len(blocks)}
    print(json.dumps({'btf_sha256': hashlib.sha256(a.btf.read_bytes()).hexdigest(),
                      'types': found, 'match': True,
                      'scope': 'Selected kernel BTF types only. No module was loaded.'}, indent=2))

if __name__ == '__main__':
    main()
