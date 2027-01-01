#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build and verify host-only standalone and split BTF for a linked ARM64 module."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

FLAGS = ('--btf_gen_floats', '-j1', '--skip_encoding_btf_inconsistent_proto',
         '--btf_gen_optimized', '--lang_exclude=rust')


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def output(*args):
    return subprocess.check_output(args, text=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--candidate', type=Path, required=True)
    p.add_argument('--base-btf', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True, help='New host directory')
    a = p.parse_args()
    version = output('pahole', '--version').strip()
    if version != 'v1.25':
        raise SystemExit('This review requires Android pahole v1.25')
    if 'AArch64' not in output('readelf', '-h', str(a.candidate)):
        raise SystemExit('Expected an ARM64 ELF')
    sections = output('readelf', '-SW', str(a.candidate))
    if '.BTF' in sections or '.debug_info' not in sections:
        raise SystemExit('Expected an unmodified ELF with DWARF and no BTF or BTF IDs')
    objcopy = shutil.which('llvm-objcopy')
    if not objcopy:
        raise SystemExit('llvm-objcopy is required')
    env = dict(os.environ, LLVM_OBJCOPY=objcopy)
    a.out.mkdir(parents=True, exist_ok=False)
    standalone = a.out / 'standalone.btf'
    subprocess.run(['pahole', '--btf_encode_detached=' + str(standalone), *FLAGS,
                    str(a.candidate)], check=True, env=env)
    output('bpftool', 'btf', 'dump', 'file', str(standalone), 'format', 'raw')
    hashes = []
    for name in ('first.ko', 'second.ko'):
        dest = a.out / name
        shutil.copyfile(a.candidate, dest)
        subprocess.run(['pahole', '-J', *FLAGS, '--btf_base=' + str(a.base_btf),
                        str(dest)], check=True, env=env)
        if '.BTF ' not in output('readelf', '-SW', str(dest)):
            raise SystemExit('No split BTF section')
        output('bpftool', '-B', str(a.base_btf), 'btf', 'dump', 'file', str(dest),
               'format', 'raw')
        hashes.append(sha(dest))
    result = {'candidate_sha256': sha(a.candidate), 'base_btf_sha256': sha(a.base_btf),
              'standalone_btf_sha256': sha(standalone), 'split_elf_sha256': hashes,
              'split_reproducible': hashes[0] == hashes[1], 'pahole_version': version,
              'flags': list(FLAGS),
              'scope': 'Host-only BTF encoding and parsing. No device load or ABI acceptance test.'}
    print(json.dumps(result, indent=2))
    return 0 if result['split_reproducible'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
