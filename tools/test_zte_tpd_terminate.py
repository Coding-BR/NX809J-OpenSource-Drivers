#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare command termination with mocked completion state and logging."""
import argparse
import hashlib
import itertools
import json
import re
from pathlib import Path
from test_zte_tpd_static_config import StaticConfig, TCM, put, string_at
from test_zte_tpd_buffer_copy import arm, STACK, STOP

class Terminate(StaticConfig):
    extra_stubs = ("completion_done", "complete")

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x, y = (uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(2))
        if name == "_printk":
            fmt, fn = string_at(uc, x), string_at(uc, y)
            n = len(re.findall(r"%[0-9]*[dxX]", fmt))
            args = tuple(uc.reg_read(arm.UC_ARM64_REG_X0+i) & 0xffffffff for i in range(2, 2+n))
            self.calls.append((name, fmt, fn, args))
            result = 0
        elif name in ("completion_done", "complete"):
            done = int.from_bytes(uc.mem_read(x, 4), "little")
            status = int.from_bytes(uc.mem_read(TCM+0x1f8, 4), "little")
            self.calls.append((name, x, done, status))
            if name == "complete" and done != 0xffffffff:
                put(uc, x, "<I", done+1)
            result = int(bool(done)) if name == "completion_done" else 0
        else:
            return super().service(uc, pc, size, ctx)
        uc.reg_write(arm.UC_ARM64_REG_X0, result)

    def run_term(self, present, status, code, done):
        uc = self.uc
        self.calls, self.trapped = [], False
        uc.mem_write(TCM, bytes([0xa5])*0x240)
        put(uc, TCM+0x1f8, "<IB", status, code)
        put(uc, TCM+0x220, "<I", done)
        for reg,val in ((arm.UC_ARM64_REG_X0, TCM if present else 0),
                        (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK+0xfff0)):
            uc.reg_write(reg,val)
        uc.emu_start(self.start, STOP, count=5000)
        if self.trapped or uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Termination did not return")
        return self.calls.copy(), bytes(uc.mem_read(TCM, 0x240)).hex()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock",type=Path,required=True)
    p.add_argument("--candidate",type=Path,required=True)
    a=p.parse_args()
    old,new=[Terminate(path,"syna_tcm_v1_terminate") for path in (a.stock,a.candidate)]
    count,failed,examples=0,0,[]
    for case in itertools.product((False,True),(0,1,2,3,0xffffffff),(0,1,127,255),(0,1,2,0xffffffff)):
        x,y=old.run_term(*case),new.run_term(*case)
        count+=1
        if x!=y:
            failed+=1
            if len(examples)<4: examples.append(dict(case=case,stock=x[0],candidate=y[0]))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count,passed=count-failed,match=not failed,examples=examples,
                          device_access=False,scope="Mocked completion state, status transitions and logging"),indent=2))
    if failed: raise SystemExit(1)
if __name__=="__main__":
    main()
