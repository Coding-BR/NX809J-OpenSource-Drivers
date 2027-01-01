#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build four local FastRPC wait control-flow variants in a new directory."""
import argparse
import subprocess
import json
import hashlib
import shutil
from pathlib import Path
from compare_arm64_function_branches import inspect

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
for name in ("kernel", "kernel-out", "symvers", "stock", "output"):
    parser.add_argument("--" + name, type=Path, required=True)
args = parser.parse_args()
d = args.root.resolve()
w = args.output.resolve()
if w.exists() or any(c in str(w) for c in " ()"):
    raise SystemExit("Use a new output path without spaces or parentheses")
w.mkdir(parents=True)
out = w / "module"
shutil.copytree(d / "variants/nx809j-fastrpc-port", out)
file=out/'dsp/fastrpc.c'
base=(d/'variants/nx809j-fastrpc-port/dsp/fastrpc.c').read_text()
start=base.index('int fastrpc_dspsignal_wait('); end=base.index('\nstatic int fastrpc_dspsignal_create(',start)
body=base[start:end]
old1="""		if (s->state == DSPSIGNAL_STATE_SIGNALED) {
			reinit_completion(&s->comp);
			s->state = DSPSIGNAL_STATE_PENDING;
		} else if (s->state == DSPSIGNAL_STATE_CANCELED ||
			   s->state == DSPSIGNAL_STATE_UNUSED) {
			err = -EINTR;
		}"""
new1="""		switch (s->state) {
		case DSPSIGNAL_STATE_SIGNALED:
			reinit_completion(&s->comp);
			s->state = DSPSIGNAL_STATE_PENDING;
			break;
		case DSPSIGNAL_STATE_CANCELED:
		case DSPSIGNAL_STATE_UNUSED:
			err = -EINTR;
			break;
		default:
			break;
		}"""
old2="""	if (s->state == DSPSIGNAL_STATE_SIGNALED) {
		s->state = DSPSIGNAL_STATE_PENDING;
		dev_dbg(fl->cctx->dev, "Signal %u completed\\n", signal_id);
	} else if ((s->state == DSPSIGNAL_STATE_CANCELED) || (s->state == DSPSIGNAL_STATE_UNUSED)) {
		dev_dbg(fl->cctx->dev, "Signal %u cancelled or destroyed\\n", signal_id);
		err = -EINTR;
	}"""
new2="""	switch (s->state) {
	case DSPSIGNAL_STATE_SIGNALED:
		s->state = DSPSIGNAL_STATE_PENDING;
		dev_dbg(fl->cctx->dev, "Signal %u completed\\n", signal_id);
		break;
	case DSPSIGNAL_STATE_CANCELED:
	case DSPSIGNAL_STATE_UNUSED:
		dev_dbg(fl->cctx->dev, "Signal %u cancelled or destroyed\\n", signal_id);
		err = -EINTR;
		break;
	default:
		break;
	}"""
assert old1 in body and old2 in body
variants={'baseline':body,'initial-switch':body.replace(old1,new1),
          'final-switch':body.replace(old2,new2),'both-switches':body.replace(old1,new1).replace(old2,new2)}
stock=args.stock.resolve()
original=inspect(stock); results=[]
for name,source in variants.items():
 file.write_text(base[:start]+source+base[end:])
 command=['make','-j8','-C',str(args.kernel.resolve()),'O='+str(args.kernel_out.resolve()),
          'ARCH=arm64','LLVM=1','KBUILD_GENDWARFKSYMS_STABLE=1','M='+str(out),'NX809J_ROOT='+str(d),
          'KCFLAGS=-ffile-prefix-map='+str(out)+'=../vendor/qcom/opensource/dsp-kernel',
          'KBUILD_EXTRA_SYMBOLS='+str(args.symvers.resolve()),'modules']
 with (w/(name+'.log')).open('w') as log:
  subprocess.run(command,stdout=log,stderr=subprocess.STDOUT,check=True)
 module=out/'frpc-adsprpc.ko'; actual=inspect(module)
 matches=[n for n,v in original.items() if n in actual and v['branch_normalized_sha256']==actual[n]['branch_normalized_sha256']]
 results.append(dict(variant=name,normalized_matches=len(matches),wait_size=actual['fastrpc_dspsignal_wait']['size'],
                     wait_matches='fastrpc_dspsignal_wait' in matches,sha256=hashlib.sha256(module.read_bytes()).hexdigest()))
 print(name,results[-1],flush=True)
(w/'results.json').write_text(json.dumps(results,indent=2)+'\n')
