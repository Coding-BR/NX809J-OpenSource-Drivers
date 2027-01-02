#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Rebuild the pinned CoreSight core twice in new local directories."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
STOCK_SHA = 'cf84d331c792244f0a90775c65700726ac685650ee30120a2196b00634957f0d'
SYMVERS_SHA = '886996810b0a69c41a73e640f21f86345f92b2d0eb9c97da07d69187e5f9b08b'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('kernel', 'kernel-out', 'clang-bin', 'symvers', 'stock', 'output'):
        p.add_argument('--' + name, required=True, type=Path)
    a = p.parse_args()
    for k, v in vars(a).items():
        setattr(a, k, v.resolve())
    if a.output.exists() or any(c in str(a.output) for c in ' ()'):
        p.error('Use a new output path without spaces or parentheses')
    if sha(a.stock) != STOCK_SHA or sha(a.symvers) != SYMVERS_SHA:
        p.error('Stock module or provider symvers differs from the pinned inputs')
    for entry in json.loads((ROOT / 'references/nx809j-coresight-source-abi/sources.json').read_text()):
        if sha(ROOT / entry['path']) != entry['sha256']:
            p.error('Source hash differs: ' + entry['path'])
    a.output.mkdir(parents=True)
    env = os.environ.copy()
    env['PATH'] = str(a.clang_bin) + os.pathsep + env['PATH']
    env['LD_LIBRARY_PATH'] = str(a.clang_bin.parent / 'lib') + os.pathsep + env.get('LD_LIBRARY_PATH', '')
    hashes = []
    for name in ('a', 'b'):
        folder = a.output / name
        folder.mkdir()
        kernel_out, module = folder / 'kernel-out', folder / 'module'
        shutil.copytree(a.kernel_out, kernel_out, symlinks=True)
        shutil.copytree(ROOT / 'drivers/coresight', module)
        config = kernel_out / '.config'
        text = config.read_text()
        if text.count('CONFIG_LOCALVERSION="-4k"') != 1:
            p.error('Expected the prepared device configuration with local version -4k')
        config.write_text(text.replace('CONFIG_LOCALVERSION="-4k"', 'CONFIG_LOCALVERSION="-maybe-dirty-4k"'))
        base = ['make', '-C', str(a.kernel), 'O=' + str(kernel_out), 'ARCH=arm64', 'LLVM=1']
        def run(args, log):
            with (folder / log).open('w') as stream:
                subprocess.run(base + args, env=env, stdout=stream, stderr=subprocess.STDOUT, check=True)
        run(['syncconfig'], 'sync.log')
        run(['prepare'], 'prepare.log')
        flags = (f'-fmacro-prefix-map={module}=../soc-repo/drivers/hwtracing/coresight '
                 f'-fdebug-prefix-map={module}=../soc-repo/drivers/hwtracing/coresight '
                 f'-fdebug-prefix-map={kernel_out}=../nx809j-kernel-out '
                 f'-DCONFIG_CORESIGHT=1 -include {module}/include/linux/coresight.h -I{module}/include')
        run(['KBUILD_GENDWARFKSYMS_STABLE=1', 'KBUILD_SYMTYPES=1', 'CONFIG_DEBUG_INFO_BTF=',
             'CONFIG_DEBUG_INFO_BTF_MODULES=', 'M=' + str(module), 'KCFLAGS=' + flags,
             'KBUILD_EXTRA_SYMBOLS=' + str(a.symvers), 'modules'], 'build.log')
        hashes.append(sha(module / 'coresight.ko'))
    result = {'stock_sha256': STOCK_SHA, 'symvers_sha256': SYMVERS_SHA,
              'build_sha256': hashes, 'identical': hashes[0] == hashes[1],
              'localversion': '-maybe-dirty-4k', 'device_access': False}
    (a.output / 'build-review.json').write_text(json.dumps(result, indent=2) + '\n')
    if not result['identical']:
        raise SystemExit('Independent builds differ')


if __name__ == '__main__':
    main()
