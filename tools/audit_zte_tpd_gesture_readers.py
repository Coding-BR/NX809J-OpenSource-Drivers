#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Audit the typed open and release build without requiring unchanged code sections."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from audit_zte_tpd_link_repro import allocated, versions


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def magic(path):
    return subprocess.check_output(['modinfo', '-F', 'vermagic', str(path)], text=True).strip()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('stock', 'previous', 'first', 'second', 'functions', 'output'):
        p.add_argument('--' + name, type=Path, required=True)
    a = p.parse_args()
    stock = versions(a.stock, '--show-modversions')
    previous = versions(a.previous, '--show-modversions')
    current = versions(a.first, '--show-modversions')
    old_sections, old_relocs = allocated(a.previous)
    new_sections, new_relocs = allocated(a.first)
    functions = json.loads(a.functions.read_text())
    if functions['candidate_sha256'] != sha(a.first) or functions['stock_sha256'] != sha(a.stock):
        raise SystemExit('Function report does not match inputs')
    checks = dict(reproducible=sha(a.first) == sha(a.second),
                  imports_unchanged=current == previous,
                  stock_imports_match=all(current.get(n) == c for n, c in stock.items()),
                  exports_match_stock=versions(a.first, '--show-exports') == versions(a.stock, '--show-exports'))
    report = dict(stock_sha256=sha(a.stock), previous_sha256=sha(a.previous),
                  first_sha256=sha(a.first), second_sha256=sha(a.second),
                  source_sha256={name: sha(Path(__file__).resolve().parents[1] / 'drivers/zte_tpd' / name)
                                 for name in ('syna_sysfs_info_show.c', 'syna_sysfs_pwr_store.c', 'syna_sysfs_irq_en_store.c', 'syna_sysfs_fw_update_store.c', 'syna_sysfs_create_dir.c', 'syna_sysfs_remove_dir.c', 'syna_testing_create_dir.c', 'syna_testing_remove_dir.c', 'tp_single_game_read.c', 'tp_single_tap_read.c', 'tp_single_aod_read.c', 'tp_palm_mode_read.c', 'zte_tpd_gesture_read.h')},
                  checks=checks, stock_imports=len(stock), candidate_imports=len(current),
                  stock_vermagic=magic(a.stock), candidate_vermagic=magic(a.first),
                  changed_allocated_sections=sorted(n for n in old_sections.keys() | new_sections.keys()
                                                    if old_sections.get(n) != new_sections.get(n)),
                  changed_allocated_relocations=sorted(n for n in old_relocs.keys() | new_relocs.keys()
                                                       if old_relocs.get(n) != new_relocs.get(n)),
                  normalized_function_names={k: functions[k] for k in
                      ('stock_names', 'candidate_names', 'matching_normalized_names', 'match')},
                  hardware_tested=False, signed=False,
                  scope='Diagnostic build and selected ABI checks. Code changes are expected. '
                        'No device acceptance or full equivalence is established.')
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
    return 0 if all(checks.values()) else 1


if __name__ == '__main__':
    raise SystemExit(main())
