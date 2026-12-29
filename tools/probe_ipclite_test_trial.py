#!/usr/bin/env python3
"""Read-only file identity and unloaded-state check for ipclite_test."""
import argparse, json, shlex, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--adb', default='adb')
p.add_argument('--mode', choices=('baseline', 'trial'), default='trial')
args = p.parse_args()
audit = json.loads((ROOT/'validation/ipclite-test-candidate.json').read_text())
images = json.loads((ROOT/'validation/ipclite-test-image-preflight.json').read_text())
dependency = json.loads((ROOT/'validation/ipclite-candidate.json').read_text())
def shell(command):
    return subprocess.check_output([args.adb,'shell','su','-c',shlex.quote(command)],text=True,timeout=120).replace('\r','').strip()
script = """set -e
echo model=$(getprop ro.product.model)
echo slot=$(getprop ro.boot.slot_suffix)
echo boot=$(getprop sys.boot_completed)
echo selinux=$(getenforce)
if [ -d /sys/module/ipclite_test ]; then echo state=present; else echo state=absent; fi
echo dependency=$(cat /sys/module/ipclite/initstate)
echo module=$(sha256sum /vendor_dlkm/lib/modules/ipclite_test.ko | cut -d ' ' -f 1)
echo vendor=$(sha256sum /dev/block/mapper/vendor_dlkm_a | cut -d ' ' -f 1)
echo vbmeta=$(sha256sum /dev/block/by-name/vbmeta_a | cut -d ' ' -f 1)
"""
values = dict(line.split('=',1) for line in shell(script).splitlines() if '=' in line)
note = subprocess.check_output([args.adb,'exec-out','cat','/sys/module/ipclite/notes/.note.gnu.build-id'],timeout=30)
values['dependency_build_id'] = note[16:].hex() if note[:16].hex()=='040000001400000003000000474e5500' else ''
pair = images['recovery_sha256' if args.mode=='baseline' else 'test_sha256']
expected = dict(model='NX809J',slot='_a',boot='1',selinux='Enforcing',state='absent',
                dependency='live',dependency_build_id=dependency['candidate_build_id'],
                module=audit['stock_sha256' if args.mode=='baseline' else 'candidate_signed_sha256'],
                vendor=pair['vendor_dlkm.img'],vbmeta=pair['vbmeta.img'])
failures = [k for k,v in expected.items() if values.get(k)!=v]
print(json.dumps(dict(status='PASS' if not failures else 'NOT_VERIFIED',mode=args.mode,read_only=True,
                      values=values,failures=failures,loaded=False,kernel_acceptance_tested=False,
                      hardware_function_tested=False),indent=2))
if failures: raise SystemExit(1)
