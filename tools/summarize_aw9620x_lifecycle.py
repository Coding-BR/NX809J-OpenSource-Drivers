#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Summarize two diagnostic AW9620x builds without claiming stock equivalence."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def versions(path):
    text = subprocess.check_output(['modprobe', '--show-modversions', str(path)], text=True)
    return {name: crc for crc, name in (line.split() for line in text.splitlines())}


def magic(path):
    return subprocess.check_output(['modinfo', '-F', 'vermagic', str(path)], text=True).strip()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'first', 'second', 'functions', 'runtime', 'output'):
        p.add_argument('--' + name, type=Path, required=True)
    p.add_argument('--difference', default='Linux input device ownership during removal and probe failure',
                   help='Document intentional source differences')
    a = p.parse_args()
    stock, candidate = versions(a.stock), versions(a.first)
    functions = json.loads(a.functions.read_text())
    count = sum(bool(v['stock'] and v['candidate'] and v['direct_external_branches_match']
                     and v['stock']['raw_sha256'] == v['candidate']['raw_sha256'])
                for v in functions.values())
    first, second = sha(a.first), sha(a.second)
    result = {'stock_sha256': sha(a.stock), 'candidate_sha256': first,
              'repeat_sha256': second, 'identical_builds': first == second,
              'stock_imports': len(stock), 'candidate_imports': len(candidate),
              'matching_imports': sum(candidate.get(n) == v for n, v in stock.items()),
              'stock_vermagic': magic(a.stock), 'candidate_vermagic': magic(a.first),
              'function_names': len(functions), 'matching_raw_and_external_functions': count,
              'normalized_runtime_match': json.loads(a.runtime.read_text())['match'],
              'intentional_difference': a.difference,
              'device_test': False, 'signed': False, 'strict_equivalence': False}
    a.output.write_text(json.dumps(result, indent=2) + '\n')
    return 0 if result['identical_builds'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
