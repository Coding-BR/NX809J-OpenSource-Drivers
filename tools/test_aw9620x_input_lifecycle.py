#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Test candidate input ownership with host-side Linux API stubs."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'variants/nx809j-aw9620x-port/aw9620x.c'


def function(source, signature):
    start = source.index(signature)
    brace = source.index('{', start)
    depth = 0
    for pos in range(brace, len(source)):
        if source[pos] == '{':
            depth += 1
        elif source[pos] == '}':
            depth -= 1
            if not depth:
                return source[start:pos + 1]
    raise ValueError('Unterminated function')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', required=True, type=Path)
    a = p.parse_args()
    source = SOURCE.read_text()
    functions = ('static void aw9620x_input_unregister(',
                 'static int32_t aw9620x_input_init(')
    code = '\n\n'.join(function(source, sig) for sig in functions) + '\n'
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder / 'candidate_input.inc').write_text(code)
        subprocess.run(['cc', '-std=c11', '-Wall', '-Wextra', '-Werror', '-I', str(folder),
                        str(ROOT / 'tools/aw9620x_input_lifecycle_harness.c'),
                        '-o', str(folder / 'test')], check=True)
        cases = int(subprocess.check_output([str(folder / 'test')], text=True))
    result = {'cases': cases, 'source_sha256': hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
              'scope': 'Candidate ownership only. Allocation, registration and release are '
                       'host stubs. No kernel or hardware test and no stock equivalence claim.'}
    a.output.write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
