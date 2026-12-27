#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compile the actual touch routines with two include sets and trace generated versions."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
from audit_zte_power_supply_abi import versions, sha256

NAMES = ('tpd_touch_press', 'tpd_touch_release')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--build', type=Path, required=True)
    ap.add_argument('--stock', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True)
    source = args.build.resolve() / 'module'
    gen = Path(os.environ['KERNEL_OUT']) / 'scripts/gendwarfksyms/gendwarfksyms'
    stock = versions(args.stock, '--show-exports')
    report = dict(stock_sha256=sha256(args.stock), stock={name: stock[name] for name in NAMES})
    for variant in ('combined_headers', 'input_algorithm'):
        scratch = out / variant
        scratch.mkdir()
        for file in [*source.glob('*.h'), *(source / (n+'.c') for n in NAMES)]:
            shutil.copy2(file, scratch)
        shutil.copytree(source / 'include', scratch / 'include')
        config = (source / 'Makefile').read_text()
        if variant == 'combined_headers':
            config = ''.join(s for s in config.splitlines(keepends=True) if '-DZTE_TPD_INPUT_ALGORITHM' not in s)
        (scratch / 'Makefile').write_text(config)
        with (scratch / 'build.log').open('w') as log:
            subprocess.run(['make', '-j2', '-C', os.environ['KERNEL_SOURCE'], 'O='+os.environ['KERNEL_OUT'],
                            'ARCH=arm64', 'LLVM=1', 'KBUILD_GENDWARFKSYMS_STABLE=1', 'M='+str(scratch),
                            *(n+'.o' for n in NAMES)], stdout=log, stderr=subprocess.STDOUT, check=True)
        rows = {}
        for name in NAMES:
            types = scratch / (name + '.symtypes')
            result = subprocess.check_output([gen, '--stable', '-T', types, scratch / (name+'.o')],
                                             text=True, input=name+'\n')
            tag, sym, crc = result.strip().split()
            if tag != '#SYMVER' or sym != name:
                raise ValueError(result)
            records = sorted(types.read_text().splitlines())
            rows[name] = dict(crc=crc, stock_match=crc==stock[name], records=len(records),
                              type_set_sha256=hashlib.sha256('\n'.join(records).encode()).hexdigest(),
                              signature=next(line for line in records if line.startswith(name+' ')))
        report[variant] = rows
    report['same_signatures'] = all(report['input_algorithm'][n]['signature'] ==
                                    report['combined_headers'][n]['signature'] for n in NAMES)
    print(json.dumps(report, indent=2))
    if not report['same_signatures'] or not all(
            report['input_algorithm'][n]['stock_match'] and not report['combined_headers'][n]['stock_match']
            for n in NAMES):
        raise SystemExit('Unexpected version results')


if __name__ == '__main__':
    main()
