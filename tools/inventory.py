"""Generate public metadata from an extracted NX809J vendor_dlkm/lib/modules."""
import csv, hashlib, json, subprocess, sys
from pathlib import Path
from collections import Counter
from html import escape

root = Path(__file__).resolve().parents[1]
src = Path(sys.argv[1])
out = root / 'inventory'
out.mkdir(exist_ok=True)
host = {x['driver']: x['status'] for x in json.loads((root/'validation/host.json').read_text())}
def norm(x):
    return x.replace('-', '_')

def info(p, field):
    return ' '.join(subprocess.check_output(['modinfo','-F',field,str(p)],text=True).split())

dep = {}
for line in (src/'modules.dep').read_text().splitlines():
    path, rest = line.split(':',1)
    if path.startswith('/vendor/'):
        dep[Path(path).name] = [Path(x).stem for x in rest.split()]
soft = {}
for line in (src/'modules.softdep').read_text().splitlines():
    if line.startswith('softdep '):
        _, key, value = line.split(None,2)
        soft.setdefault(norm(key),[]).append(value)
files = sorted(src.glob('*.ko'))
if len(files)!=305 or set(dep)!={p.name for p in files}:
    raise ValueError('Expected the complete NX809J inventory and matching modules.dep')
users = Counter(norm(x) for deps in dep.values() for x in set(deps))
hints = dict(line.split(' ',1) for line in """adsp_sleepmon ADSP sleep monitoring
bcl_pmic5 PMIC battery current limits
bcl_soc Battery current limits and state of charge
cdsprm Compute DSP resource management
coresight-uetm CoreSight tracing
cpucp_log CPU coprocessor logging
ddr_cdev DDR character device
f_fs_ipc_log FunctionFS IPC logging
frpc-adsprpc DSP remote procedure calls
governor_msm_adreno_ro Adreno GPU frequency governor
governor_msm_adreno_tz Adreno GPU frequency governor
heap_mem_ext_v01 Heap memory extension interface
i3c-master-msm-geni GENI I3C controller
ipclite_test IPC Lite tests
lt9611uxc Display bridge
msm-eva EVA vision acceleration
msm_performance Performance management
msm_sharedmem Shared memory
msm_sysstats System statistics
msm_video Video processing
qcom-i2c-pmic PMIC I2C interface
qpace_drv QPACE interface
qti_qmi_sensor_v2 QMI sensor interface
sdca_registers_dlkm SDCA audio registers
smmu_proxy_dlkm SMMU proxy
spi-msm-geni GENI SPI controller
spmi-pmic-arb-debug SPMI PMIC arbiter diagnostics
thermal_pause Thermal management""".splitlines())
aliases = {'qcom-rng':'qcom_rng', 'phy-qcom-eusb2-repeater':'phy_qcom_eusb2_repeater', 'phy-generic':'phy_generic'}
rows=[]
for p in files:
    n=p.stem
    candidate_path='drivers/'+aliases.get(n,n)
    candidate=(root/candidate_path/'Makefile').exists()
    desc=info(p,'description')
    origin='modinfo'
    if n=='zte_imem_info':
        desc,origin='Board ID and DDR information / Placa e memória DDR','IMEM'
    elif n=='zlog_exception':
        desc,origin='ZLOG exception reporting / Registro de exceções ZLOG','source'
    elif not desc:
        desc,origin=hints.get(n,'RMNET network component / Rede RMNET' if n.startswith('rmnet_') else 'Unknown / Desconhecida'),'estimate'
    count=users[norm(n)]
    priority='P1' if candidate or n in ('nubia_hw_version','zlog_test') else 'P2' if count else 'P3'
    rows.append(dict(file=p.name,function=desc,basis=origin,license_tag=info(p,'license') or '?',
        source=candidate_path if candidate else '?',reconstruction='partial' if n=='zte_tpd' else 'candidate' if candidate else '?',
        host=host.get(n,'?'),device='probe only' if n=='zte_imem_info' else '?',priority=priority,
        consumers=count,depends=info(p,'depends'),modules_dep=' '.join(dep[p.name]),
        softdep=' | '.join(soft.get(norm(n),[])),sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
with (out/'vendor_dlkm.csv').open('w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
def cell(v):
    return escape(str(v)).replace('|','&#124;')
for lang,header in [('pt','Módulo|Função declarada ou estimada|Base|Fonte|Reconstrução|PC|Aparelho|Prioridade|Dependências diretas'),('en','Module|Declared or estimated function|Basis|Source|Reconstruction|Host|Device|Priority|Direct dependencies')]:
    lines=['# NX809J · vendor_dlkm','', '[Guia / Guide](README.md) · [CSV](vendor_dlkm.csv) · 305 .ko','',header,'|'.join(['---']*9)]
    for x in rows:
        link='[C](../'+x['source']+'/)' if x['source']!='?' else '?'
        labels={'partial':'parcial','candidate':'candidato','probe only':'só variante','estimate':'estimativa','source':'fonte','NO_HARNESS':'sem suíte'} if lang=='pt' else {}
        cells=[x['file'],x['function'],x['basis'],link,x['reconstruction'],x['host'],x['device'],x['priority'],x['depends'].replace(',',', ') or '—']
        lines.append('|'.join(cell(labels.get(v,v)) for v in cells))
    (out/(lang+'.md')).write_text('\n'.join(lines)+'\n')
for k in ('basis','reconstruction','priority','host'):
    print(k,Counter(x[k] for x in rows))
