#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build an isolated mem_buf object and compare its exported type closure to device BTF."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ('kernel', 'kernel-out', 'clang-bin', 'device-btf', 'stock', 'output'):
        p.add_argument('--' + arg, type=Path, required=True)
    a = p.parse_args()
    for name, value in vars(a).items():
        setattr(a, name, value.resolve())
    if a.output.exists() or any(c in str(a.output) for c in ' ()'):
        p.error('Output must be a new path without spaces or parentheses')
    plan = json.loads((ROOT / 'references/nx809j-mem-buf/sources.json').read_text())
    if sha(a.stock) != plan['stock_sha256']:
        p.error('Stock module hash differs from the pinned reference')
    for entry in plan['files']:
        if sha(ROOT / entry['path']) != entry['sha256']:
            p.error('Source hash differs: ' + entry['path'])
    if sha(ROOT / 'drivers/mem_buf/Kbuild') != plan['kbuild_sha256']:
        p.error('Kbuild hash differs')
    config = (a.kernel_out / '.config').read_text()
    if 'CONFIG_GENDWARFKSYMS=y' not in config:
        p.error('The kernel output must enable DWARF symbol versioning')
    a.output.mkdir(parents=True)
    candidate = a.output / 'candidate'
    shutil.copytree(ROOT / 'drivers/mem_buf', candidate)
    env = os.environ.copy()
    env['PATH'] = str(a.clang_bin) + os.pathsep + env['PATH']
    env['LD_LIBRARY_PATH'] = str(a.clang_bin.parent / 'lib') + os.pathsep + env.get('LD_LIBRARY_PATH', '')
    env['LIBCLANG_PATH'] = str(a.clang_bin.parent / 'lib')
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    cmd = ['make', '-j8', '-C', str(a.kernel), 'O=' + str(a.kernel_out), 'ARCH=arm64',
           'LLVM=1', 'KBUILD_GENDWARFKSYMS_STABLE=1', 'KBUILD_SYMTYPES=1',
           'CONFIG_DEBUG_INFO_BTF=', 'CONFIG_DEBUG_INFO_BTF_MODULES=',
           'M=' + str(candidate), 'mem_buf.o']
    with (a.output / 'build.log').open('w') as log:
        subprocess.run(cmd, env=env, stdout=log, stderr=subprocess.STDOUT, check=True)
    obj = candidate / 'source/drivers/soc/qcom/mem_buf/mem-buf-gh.o'
    gendwarf = a.kernel_out / 'scripts/gendwarfksyms/gendwarfksyms'
    with (a.output / 'stable-versions.txt').open('w') as log:
        version = subprocess.run([str(gendwarf), '--stable', '--dump-versions', '-T',
                                  str(a.output / 'stable.symtypes'), str(obj)],
                                 input='prepare_altmap\n', text=True, capture_output=False,
                                 stdout=subprocess.PIPE, stderr=log, check=True, env=env).stdout
    match = re.fullmatch(r'#SYMVER prepare_altmap (0x[0-9a-fA-F]+)\s*', version)
    if not match:
        raise ValueError('Unexpected gendwarfksyms output')
    subprocess.run(['pahole', '--btf_encode_detached=' + str(a.output / 'candidate.btf'), str(obj)],
                   env=env, check=True)
    subprocess.run([os.sys.executable, str(ROOT / 'tools/compare_btf_symbol_closure.py'),
                    '--symbol', 'prepare_altmap', '--symtypes', str(a.output / 'stable.symtypes'),
                    '--candidate-btf', str(a.output / 'candidate.btf'), '--device-btf', str(a.device_btf),
                    '--output', str(a.output / 'closure.json')], env=env, check=True)
    stock_versions = subprocess.check_output(['modprobe', '--show-exports', str(a.stock)], text=True)
    stock_crc = dict((name, crc) for crc, name in
                     (line.split() for line in stock_versions.splitlines() if line.strip()))['prepare_altmap']
    report = dict(stock_sha256=sha(a.stock), object_sha256=sha(obj),
                  stock_crc=stock_crc, candidate_crc=match[1],
                  crc_match=stock_crc.lower() == match[1].lower(),
                  scope='Offline type review only. No module loaded or CRC overridden.',
                  input_sha256=dict(device_btf=sha(a.device_btf),
                                    stable_symtypes=sha(a.output / 'stable.symtypes'),
                                    candidate_btf=sha(a.output / 'candidate.btf'),
                                    gendwarfksyms=sha(gendwarf)))
    (a.output / 'review.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
