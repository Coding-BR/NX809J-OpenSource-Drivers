#!/usr/bin/env python3
"""Exercise Gunyah trace availability with simulated buffer headers."""
from pathlib import Path
import re
import subprocess
import tempfile
root=Path(__file__).resolve().parents[1]
s=(root/'drivers/gunyah_trace/gunyah_trace.c').read_text()
m=re.search(r'^static bool gunyah_trace_available\(.*?^\}',s,re.M|re.S)
if not m: raise ValueError('availability')
prefix=r"""
#include <assert.h>
#include <stdbool.h>
#include <stdio.h>
struct header { unsigned wrap_count, index; };
struct gunyah_trace_buf { struct header *header; };
struct status { int lock; unsigned last_wrap_cnt, last_index; };
struct gunyah_trace_file_data { struct status *trace_buf_status; };
static struct gunyah_trace_data { int trace_buf_cnt; struct gunyah_trace_buf *buf; } gunyah_trace_data;
#define spin_lock_irqsave(lock, flags) do { (void)(lock); (flags)=0; } while (0)
#define spin_unlock_irqrestore(lock, flags) do { (void)(lock); (void)(flags); } while (0)
"""
suffix=r"""
int main(void) {
 struct header h[2]={{1,4},{3,2}};
 struct gunyah_trace_buf b[2]={{&h[0]},{&h[1]}};
 struct status st[2]={{0,1,4},{0,3,2}};
 struct gunyah_trace_file_data f={st};
 gunyah_trace_data.buf=b; gunyah_trace_data.trace_buf_cnt=2;
 assert(!gunyah_trace_available(&f));
 h[0].index++; assert(gunyah_trace_available(&f)); h[0].index--;
 h[1].wrap_count++; assert(gunyah_trace_available(&f)); h[1].wrap_count--;
 gunyah_trace_data.trace_buf_cnt=0; assert(!gunyah_trace_available(&f));
 puts("PASS: 4 simulated Gunyah trace availability checks"); return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
 d=Path(tmp);(d/'test.c').write_text(prefix+m.group(0)+suffix)
 subprocess.run(['cc','-std=c11','-Wall','-Werror','-fsanitize=undefined','-o',str(d/'test'),str(d/'test.c')],check=True)
 subprocess.run([str(d/'test')],check=True)
