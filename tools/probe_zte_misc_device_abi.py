#!/usr/bin/env python3
"""Read-only ADB probe for zte_misc ABI evidence. Runs entirely on the host.

Requires an already authorized root shell, kmod's modprobe and optionally
bpftool. No module is loaded and no device files are created.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from compare_module_versions import versions
from compare_zte_misc_exports import export_crcs

MODULES = ('zte_misc', 'zte_charger_policy', 'zlog_test', 'qti_battery_charger')
ROOTS = ('/vendor_dlkm/lib/modules', '/vendor/lib/modules', '/lib/modules')
TYPE_NAMES = re.compile(r"\b(?:zte_misc_ops|zte_misc_register_callback|"
                        r"zte_misc_get_node_val|zte_charger_policy)\b")
CONFIG_KEYS = ('CFI_CLANG', 'MODVERSIONS', 'GENDWARFKSYMS', 'EXTENDED_MODVERSIONS',
               'DEBUG_INFO_BTF', 'DEBUG_INFO_BTF_MODULES')


def run(adb, args, data=None):
    return subprocess.run([adb, *args], input=data, capture_output=True,
                          check=True, timeout=90).stdout


def shell(adb, script):
    return run(adb, ['shell', 'su', '-c', 'sh'], script.encode()).decode()


def read_device(adb, path):
    # Paths are constructed from fixed names and roots or validated below.
    if not re.fullmatch(r'/[A-Za-z0-9_./-]+', path):
        raise ValueError('Invalid device path')
    return run(adb, ['exec-out', f"su -c 'cat {path}'"])


def inspect_btf(path):
    if not shutil.which('bpftool'):
        return {'status': 'bpftool unavailable', 'matching_names': []}
    proc = subprocess.Popen(['bpftool', 'btf', 'dump', 'file', str(path), 'format', 'raw'],
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    found = []
    for line in proc.stdout:
        if TYPE_NAMES.search(line):
            found.append(line.strip())
    error = proc.stderr.read()
    code = proc.wait()
    if code:
        return {'status': 'dump failed', 'error': error.strip(), 'matching_names': found}
    return {'status': 'read', 'matching_names': found}


def section_metadata(path):
    output = subprocess.check_output(['readelf', '-SW', str(path)], text=True)
    return {name: bool(re.search(r'\]\s+' + re.escape(name) + r'\s', output))
            for name in ('.debug_info', '.zdebug_info', '.BTF', '.symtab')}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--adb', default='adb')
    parser.add_argument('--candidate', type=Path)
    args = parser.parse_args()
    script = 'id -u\nuname -r\n'
    for name in MODULES:
        for root in ROOTS:
            path = f'{root}/{name}.ko'
            script += f'if [ -r {path} ]; then echo "file {name} {path}"; fi\n'
        script += f'if [ -r /sys/kernel/btf/{name} ]; then echo "btf {name}"; fi\n'
    script += '''if [ -r /sys/kernel/btf/vmlinux ]; then echo "btf vmlinux"; fi
if [ -r /proc/kcore ]; then echo "kcore readable"; else echo "kcore unavailable"; fi
if [ -r /sys/module/zte_misc/initstate ]; then
  echo "state $(cat /sys/module/zte_misc/initstate)"
fi
for h in /sys/module/zte_misc/holders/*; do
  if [ -e "$h" ]; then echo "holder ${h##*/}"; fi
done
'''
    script += ('zcat /proc/config.gz 2>/dev/null | grep -E '
               '"^CONFIG_(CFI_CLANG|MODVERSIONS|GENDWARFKSYMS|EXTENDED_MODVERSIONS|'
               'DEBUG_INFO_BTF|DEBUG_INFO_BTF_MODULES)="\n')
    lines = shell(args.adb, script).splitlines()
    if len(lines) < 2 or lines[0].strip() != '0':
        raise RuntimeError('An authorized root shell is required')
    files, btf, holders = {}, [], []
    for line in lines[2:]:
        parts = line.split()
        if len(parts) == 3 and parts[0] == 'file' and parts[1] in MODULES:
            files.setdefault(parts[1], parts[2])
        elif len(parts) == 2 and parts[0] == 'btf' and parts[1] in (*MODULES, 'vmlinux'):
            btf.append(parts[1])
        elif len(parts) == 2 and parts[0] == 'holder' and parts[1] in MODULES:
            holders.append(parts[1])
    if 'zte_misc' not in files:
        raise RuntimeError('Stock zte_misc module file unavailable')
    report = {'kernel_release': lines[1].strip(), 'root': True,
              'module_state': next((l[6:] for l in lines if l.startswith('state ')), None),
              'holders': sorted(holders), 'kcore_readable': 'kcore readable' in lines,
              'btf_available': sorted(btf), 'modules': {}, 'btf_analysis': {}}
    report['kernel_config'] = {
        key: next((l.split('=', 1)[1] for l in lines if l.startswith(f'CONFIG_{key}=')), None)
        for key in CONFIG_KEYS}
    with tempfile.TemporaryDirectory(prefix='zte-misc-device-') as directory:
        temp = Path(directory)
        for name, path in files.items():
            data = read_device(args.adb, path)
            if not data.startswith(b'\x7fELF'):
                raise ValueError(f'Expected uncompressed ELF for {name}')
            local = temp / f'{name}.ko'
            local.write_bytes(data)
            entry = {'path': path, 'sha256': hashlib.sha256(data).hexdigest(),
                     'sections': section_metadata(local)}
            if name == 'zte_misc':
                entry['exports'] = export_crcs(local)
            else:
                imported = versions(local, '--show-modversions')
                entry['zte_misc_imports'] = {k: v for k, v in imported.items()
                                             if k.startswith('zte_misc_') or
                                             k == 'zte_poweroff_charging_status'}
            report['modules'][name] = entry
        for name in btf:
            data = read_device(args.adb, f'/sys/kernel/btf/{name}')
            local = temp / f'{name}.btf'
            local.write_bytes(data)
            report['btf_analysis'][name] = inspect_btf(local)
        if args.candidate:
            candidate = export_crcs(args.candidate)
            stock = report['modules']['zte_misc']['exports']
            report['candidate'] = {name: {'stock': value, 'candidate': candidate[name],
                                         'match': value == candidate[name]}
                                   for name, value in stock.items()}
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
