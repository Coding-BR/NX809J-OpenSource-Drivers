#!/usr/bin/env python3
"""Check clock parent and selector tables in the source."""
from pathlib import Path
import re
root=Path(__file__).resolve().parents[1]
s=(root/'drivers/debugcc-alor/debugcc-alor.c').read_text()
names={n:len(re.findall(r'"[^"]*"',v)) for n,v in re.findall(r'static const char \*const (\w+_parent_names)\[\] = \{(.*?)\};',s,re.S)}
sels={n:len([x for x in re.sub(r'/\*.*?\*/','',v,flags=re.S).split(',') if x.strip()]) for n,v in re.findall(r'static int (\w+_sels)\[\] = \{(.*?)\};',s,re.S)}
pairs=[(count,sels[n.removesuffix('_parent_names')+'_sels']) for n,count in names.items() if n.removesuffix('_parent_names')+'_sels' in sels]
assert len(pairs)==9 and all(a==b and a>0 for a,b in pairs)
assert names['mc_cc_debug_mux_parent_names']==1
print('PASS: 9 simulated debug clock table checks')
