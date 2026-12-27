#!/usr/bin/env python3
"""Verify the local reboot-mode candidate, imported/exported CRCs and signature."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile
from sign_sensor_candidate import split_signature


def command(*args):
    return subprocess.check_output(args, text=True).strip()


def versions(path, option):
    return dict((name, crc) for crc, name in
                (line.split() for line in command('modprobe', option, str(path)).splitlines()))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'candidate', 'certificate', 'elf-result', 'host-result'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    payload, signature = split_signature(a.candidate.read_bytes())
    if not signature:
        raise SystemExit('Missing module signature')
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        (d / 'payload').write_bytes(payload)
        (d / 'signature').write_bytes(signature)
        subprocess.run(['openssl', 'cms', '-verify', '-binary', '-inform', 'DER',
                        '-in', str(d / 'signature'), '-content', str(d / 'payload'),
                        '-certfile', str(a.certificate), '-nointern', '-CAfile',
                        str(a.certificate), '-purpose', 'any', '-out', '/dev/null'],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    imports = [versions(x, '--show-modversions') for x in (a.stock, a.candidate)]
    exports = [versions(x, '--show-exports') for x in (a.stock, a.candidate)]
    elf = json.loads(a.elf_result.read_text())
    host = a.host_result.read_text().strip()
    info = lambda field: command('modinfo', '-F', field, str(a.candidate))
    build_id = re.search(r'Build ID:\s*([0-9a-f]+)', command('readelf', '-n', str(a.stock)))
    if not build_id:
        raise SystemExit('Stock build ID missing')
    report = {
        'stock_sha256': sha(a.stock.read_bytes()),
        'candidate_signed_sha256': sha(a.candidate.read_bytes()),
        'candidate_payload_sha256': sha(payload),
        'certificate_pem_sha256': sha(a.certificate.read_bytes()),
        'candidate_signer': info('signer'), 'candidate_version': info('version'),
        'stock_build_id': build_id.group(1),
        'stock_vermagic': command('modinfo', '-F', 'vermagic', str(a.stock)),
        'candidate_vermagic': info('vermagic'),
        'stock_versions': imports[0], 'candidate_versions': imports[1],
        'stock_exports': exports[0], 'candidate_exports': exports[1],
        'versions_match': imports[0] == imports[1], 'exports_match': exports[0] == exports[1],
        'cms_verified': True, 'elf_match': elf['match'], 'host_result': host,
        'device_installation_checked_by_audit': False,
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    if not (report['versions_match'] and report['exports_match'] and report['elf_match']
            and host == 'reboot_mode: 9 host scenarios passed'):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
