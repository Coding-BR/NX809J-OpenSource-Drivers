#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Summarize offline QMP combo evidence without treating it as a load test."""
import argparse
import hashlib
import json
from pathlib import Path
from audit_offline_candidate import run, versions
from compare_ledtrig_functions import inspect
from compare_module_runtime import compare_contents


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ('stock', 'candidate', 'emulation'):
        p.add_argument('--' + key, required=True, type=Path)
    a = p.parse_args()
    old, new = versions(a.stock), versions(a.candidate)
    sf, cf = inspect(a.stock), inspect(a.candidate)
    same = sorted(n for n in sf.keys() & cf.keys() if sf[n]['raw_sha256'] == cf[n]['raw_sha256'])
    emu = json.loads(a.emulation.read_text())
    if (emu['stock_sha256'], emu['candidate_sha256']) != (sha(a.stock), sha(a.candidate)):
        raise ValueError('Emulation refers to different modules')
    contents = compare_contents(a.stock, a.candidate)
    report = dict(status='REVIEW_REQUIRED', reconstruction_stage='PARTIAL',
        source_url='https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/kernel_platform/common/drivers/phy/qualcomm/phy-qcom-qmp-combo.c',
        stock_sha256=sha(a.stock), candidate_sha256=sha(a.candidate),
        stock_vermagic=run('modinfo', '-F', 'vermagic', str(a.stock)),
        candidate_vermagic=run('modinfo', '-F', 'vermagic', str(a.candidate)),
        stock_imports=len(old), candidate_imports=len(new),
        matching_import_versions=sum(old[n] == new[n] for n in old.keys() & new.keys()),
        missing_imports={n: old[n] for n in sorted(old.keys() - new.keys())},
        extra_imports={n: new[n] for n in sorted(new.keys() - old.keys())},
        differing_import_versions={n: [old[n], new[n]] for n in sorted(old.keys() & new.keys()) if old[n] != new[n]},
        stock_functions=len(sf), candidate_functions=len(cf),
        shared_functions=len(sf.keys() & cf.keys()), raw_identical_functions=same,
        stock_only_functions=sorted(sf.keys() - cf.keys()), candidate_only_functions=sorted(cf.keys() - sf.keys()),
        differing_content_sections=sorted(n for n, match in contents.items() if not match),
        scoped_emulation_match=emu['match'], scoped_cases=emu['cases'],
        device_access=False, hardware_tested=False, kernel_acceptance_tested=False)
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
