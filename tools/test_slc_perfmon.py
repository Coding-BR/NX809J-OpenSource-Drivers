#!/usr/bin/env python3
"""Exercise the SLC filter parsing and validation functions on the host."""
from pathlib import Path
import re
import subprocess
import tempfile
root=Path(__file__).resolve().parents[1]
source=(root/'drivers/slc_perfmon/slc_perfmon.c').read_text()
header=(root/'drivers/slc_perfmon/include/soc/qcom/slc_perfmon_scmi.h').read_text()
def extract(text, pattern):
 m=re.search(pattern,text,re.M|re.S)
 if not m: raise ValueError(pattern)
 return m.group(0)
enums=[extract(header,r'^enum '+n+r' \{.*?^\};') for n in ('fltr_idx','filter_type')]
funcs=[extract(source,r'^static (?:bool|enum filter_type|int) '+n+r'\(.*?^\}') for n in ('find_filter_index','find_filter_type','check_filter_match')]
prefix=r"""
#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <errno.h>
#include <stdio.h>
#include <string.h>
typedef uint8_t u8;
typedef uint16_t u16;
typedef uint64_t u64;
struct slc_perfmon_info_attr { u16 filter_max_match[16]; };
static bool sysfs_streq(const char *a, const char *b) {
 size_t n=strlen(a); if(n && a[n-1]=='\n') --n;
 return strlen(b)==n && !strncmp(a,b,n);
}
"""
suffix=r"""
int main(void) {
 u8 idx=99;
 struct slc_perfmon_info_attr info={{4,10,20,30,40,50}};
 assert(find_filter_index("FILTER0",&idx) && idx==FILTER_0);
 assert(find_filter_index("FILTER1\n",&idx) && idx==FILTER_1);
 assert(!find_filter_index("FILTER2",&idx));
 assert(find_filter_type("SCID")==SCID && find_filter_type("MULTISCID")==MULTISCID);
 assert(find_filter_type("PROFILING_TAG")==PROFTAG && find_filter_type("invalid")==UNKNOWN_FILTER);
 assert(check_filter_match(&info,SCID,3,3)==0 && check_filter_match(&info,SCID,4,0)==-EINVAL);
 assert(check_filter_match(&info,MULTISCID,15,15)==0 && check_filter_match(&info,MULTISCID,16,0)==-EINVAL);
 assert(check_filter_match(&info,MID,10,10)==0 && check_filter_match(&info,MID,11,0)==-EINVAL);
 puts("PASS: 8 simulated SLC filter checks"); return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
 d=Path(tmp);(d/'test.c').write_text('\n'.join([prefix,*enums,*funcs,suffix]))
 subprocess.run(['cc','-std=c11','-Wall','-Werror','-fsanitize=undefined','-o',str(d/'test'),str(d/'test.c')],check=True)
 subprocess.run([str(d/'test')],check=True)
