#!/usr/bin/env python3
"""Read-only NX809J module identity and holder check."""
import argparse,json,subprocess,shlex,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
NAME='cnss2'
SYSNAME=NAME.replace('-','_')
SLUG='cnss2'
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--adb',default='adb')
p.add_argument('--mode',choices=('baseline','trial'),default='trial')
a=p.parse_args()
audit=json.loads((ROOT/f'validation/{SLUG}-candidate.json').read_text())
images=json.loads((ROOT/f'validation/{SLUG}-image-preflight.json').read_text())
def shell(c):
 return subprocess.check_output([a.adb,'shell','su','-c',shlex.quote(c)],text=True,errors="replace",timeout=120).replace('\r','').strip()
script=f"""set -e
echo model=$(getprop ro.product.model)
echo slot=$(getprop ro.boot.slot_suffix)
echo boot=$(getprop sys.boot_completed)
echo selinux=$(getenforce)
echo state=$(cat /sys/module/{SYSNAME}/initstate)
echo holders=$(ls /sys/module/{SYSNAME}/holders | tr '\\n' ',')
echo module=$(sha256sum /vendor_dlkm/lib/modules/{NAME}.ko | cut -d ' ' -f 1)
echo vendor=$(sha256sum /dev/block/mapper/vendor_dlkm_a | cut -d ' ' -f 1)
echo vbmeta=$(sha256sum /dev/block/by-name/vbmeta_a | cut -d ' ' -f 1)
"""
values=dict(l.split('=',1) for l in shell(script).splitlines() if '=' in l)
note=subprocess.check_output([a.adb,'exec-out','cat',f'/sys/module/{SYSNAME}/notes/.note.gnu.build-id'],timeout=30)
values['build_id']=note[16:].hex() if note[:16].hex()=='040000001400000003000000474e5500' else ''
pair=images['recovery_sha256' if a.mode=='baseline' else 'test_sha256']
expected={'model':'NX809J','slot':'_a','boot':'1','selinux':'Enforcing','state':'live','module':audit['stock_sha256' if a.mode=='baseline' else 'candidate_signed_sha256'],'build_id':audit['stock_build_id' if a.mode=='baseline' else 'candidate_build_id'],'vendor':pair['vendor_dlkm.img'],'vbmeta':pair['vbmeta.img']}
failures=[k for k,v in expected.items() if values.get(k)!=v]
if set(filter(None,values.get('holders','').split(','))) != set(images['device']['holders']): failures.append('holders')
markers=sum(bool(re.search(re.escape(NAME)+r'.*(failed|error|invalid)|(?:Unknown symbol|disagrees about version).*'+re.escape(NAME),l,re.I)) for l in shell('dmesg').splitlines())
if markers: failures.append('kernel_error_markers')
import time
observations = []
for elapsed in range(0, 121, 5):
    wifi = shell("cat /sys/class/net/wlan0/operstate /sys/class/net/wlan0/carrier /sys/module/qca_cld3_peach_v2/initstate 2>/dev/null || true").splitlines()
    observations.append({"seconds": elapsed, "values": wifi})
    if wifi == ["up", "1", "live"]: break
    if a.mode == "baseline" or elapsed == 120: break
    time.sleep(5)
values["wifi_observations"] = observations
if observations[-1]["values"] != ["up", "1", "live"]:
    failures.append("wifi_observation")
    if a.mode == "trial":
        diagnostic = shell("dmesg | grep -iE 'cnss2|cnss_pci|qca_cld|wlan0|firmware' | tail -250 || true")
        (ROOT/".build/cnss2-retry-kernel-diagnostic.log").write_text(diagnostic + "\n")
print(json.dumps({'status':'PASS' if not failures else 'NOT_VERIFIED','mode':a.mode,'read_only':True,'values':values,'failures':failures,'kernel_error_marker_count':markers,'hardware_function_tested':False},indent=2))
if failures: raise SystemExit(1)
