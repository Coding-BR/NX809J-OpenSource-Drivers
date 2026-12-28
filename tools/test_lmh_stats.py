#!/usr/bin/env python3
"""Exercise the LMH frequency lookup on a host."""
from pathlib import Path
import re
import subprocess
import tempfile
root=Path(__file__).resolve().parents[1]
s=(root/'drivers/lmh_stats/lmh_stats.c').read_text()
m=re.search(r'^static int lmh_get_cpufreq_index\(.*?^\}',s,re.M|re.S)
if not m: raise ValueError('lookup')
prefix=r"""
#include <assert.h>
#include <stdio.h>
struct lmh_cpufreq_thermal_domain { unsigned int *freq_limit; unsigned int max_state; };
"""
suffix=r"""
int main(void) {
 unsigned int f[]={300,600,900};
 struct lmh_cpufreq_thermal_domain d={f,3}, empty={f,0};
 assert(lmh_get_cpufreq_index(&d,300)==0);
 assert(lmh_get_cpufreq_index(&d,600)==1);
 assert(lmh_get_cpufreq_index(&d,900)==2);
 assert(lmh_get_cpufreq_index(&d,601)==-1);
 assert(lmh_get_cpufreq_index(&empty,300)==-1);
 puts("PASS: 5 simulated LMH frequency lookup checks");
 return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
 d=Path(tmp); (d/'test.c').write_text(prefix+m.group(0)+suffix)
 subprocess.run(['cc','-std=c11','-Wall','-Werror','-fsanitize=undefined','-o',str(d/'test'),str(d/'test.c')],check=True)
 subprocess.run([str(d/'test')],check=True)
