#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Run a separate diagnostic build, keeping failures visible and outside the candidate."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
WARNINGS = ('implicit-function-declaration', 'int-conversion', 'incompatible-pointer-types',
            'pointer-to-int-cast', 'int-to-pointer-cast', 'return-type', 'self-assign',
            'uninitialized', 'sometimes-uninitialized', 'incompatible-pointer-types-discards-qualifiers')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--build', required=True, type=Path)
    ap.add_argument('--out', required=True, type=Path)
    ap.add_argument('--jobs', type=int, default=1, choices=range(1, 9))
    args = ap.parse_args()
    out = args.out.resolve()
    build = args.build.resolve()
    source = ROOT / 'drivers/zte_tpd'
    source_digest = hashlib.sha256()
    for p in sorted(source.iterdir()):
        if p.is_file() and (p.name == 'Makefile' or p.suffix in ('.c', '.h')):
            source_digest.update(p.name.encode() + b'\0' + hashlib.sha256(p.read_bytes()).digest())
            if p.read_bytes() != (build / 'module' / p.name).read_bytes():
                ap.error(f'Candidate source differs from {p.name}')
    out.mkdir(parents=True)
    module = out / 'module'
    shutil.copytree(source, module)
    shutil.copytree(build / 'module/include', module / 'include')
    with (module / 'Makefile').open('a') as f:
        f.write('\nccflags-y += -ferror-limit=0 ' + ' '.join('-Werror='+w for w in WARNINGS) + '\n')
    command = ['make', '--output-sync=target', '-k', f'-j{args.jobs}', '-C', os.environ['KERNEL_SOURCE'],
               'O=' + os.environ['KERNEL_OUT'], 'ARCH=arm64', 'LLVM=1', 'KBUILD_GENDWARFKSYMS_STABLE=1',
               'M=' + str(module), 'KBUILD_EXTRA_SYMBOLS=' + str(build / 'resolved.symvers'), 'modules']
    with (out / 'strict.log').open('w') as log:
        status = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT).returncode
    errors = defaultdict(Counter)
    counts = Counter()
    locations = []
    for line in (out / 'strict.log').read_text().splitlines():
        if ': error: ' not in line:
            continue
        match = re.match(r'^(.+?):(\d+):(\d+): error: (.*)$', line)
        if not match or not match[1].startswith(str(module) + '/'):
            raise ValueError('Non-driver compiler error. Inspect strict.log')
        file = Path(match[1]).name
        category = re.search(r'\[-W(?:error,)?-?W?([a-z-]+)\]$', match[4])
        key = category[1] if category else 'other'
        errors[file][key] += 1
        counts[key] += 1
        locations.append((file, int(match[2]), int(match[3]), key))
    if status and not errors:
        raise SystemExit('Build infrastructure failed, check strict.log')
    summaries = re.findall(r'(?m)^(?:\d+ warnings? and )?(\d+) errors? generated\.$',
                           (out / 'strict.log').read_text())
    compiler_errors = sum(map(int, summaries))
    if compiler_errors != sum(counts.values()):
        raise ValueError('Compiler summaries do not match parsed diagnostics. Inspect strict.log')
    report = dict(source_tree_sha256=source_digest.hexdigest(),
                  clean=status == 0, checks=WARNINGS, make_exit=status, diagnostics=sum(counts.values()),
                  compiler_reported_errors=compiler_errors, output_synchronized=True,
                  files=len(errors), by_type=dict(sorted(counts.items())), locations=sorted(locations))
    if (build / 'module/zte_tpd.ko').is_file():
        report['candidate_sha256'] = hashlib.sha256((build / 'module/zte_tpd.ko').read_bytes()).hexdigest()
    print(json.dumps(report, indent=2))
    if status:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
