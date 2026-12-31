#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare individual TRX bit checks and their diagnostic arguments."""
import argparse
import hashlib
import itertools
import json
import re
from pathlib import Path
from test_zte_tpd_static_config import StaticConfig, DATA, OUTPUT, put, string_at
from test_zte_tpd_buffer_copy import arm, STACK, STOP

class Bits(StaticConfig):
    def service(self,uc,pc,size,ctx):
        name=self.stubs[pc]
        if name!="_printk": return super().service(uc,pc,size,ctx)
        x,y=(uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(2))
        fmt,fn=string_at(uc,x),string_at(uc,y)
        n=len(re.findall(r"%[0-9]*[dxX]",fmt))
        args=tuple(uc.reg_read(arm.UC_ARM64_REG_X0+i)&0xffffffff for i in range(2,2+n))
        self.calls.append((name,fmt,fn,args))
        uc.reg_write(arm.UC_ARM64_REG_X0,0)
    def run_bits(self,a,b,col,row):
        uc=self.uc; self.calls,self.trapped=[],False
        put(uc,DATA,"<B",a);put(uc,OUTPUT,"<B",b)
        for reg,val in ((arm.UC_ARM64_REG_X0,DATA),(arm.UC_ARM64_REG_X1,OUTPUT),
                        (arm.UC_ARM64_REG_X2,col&0xffffffff),(arm.UC_ARM64_REG_X3,row&0xffffffff),
                        (arm.UC_ARM64_REG_X30,STOP),(arm.UC_ARM64_REG_SP,STACK+0xfff0)):
            uc.reg_write(reg,val)
        uc.emu_start(self.start,STOP,count=5000)
        if self.trapped or uc.reg_read(arm.UC_ARM64_REG_PC)!=STOP: raise ValueError("Bit check did not return")
        return uc.reg_read(arm.UC_ARM64_REG_X0)&255,self.calls.copy()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock",type=Path,required=True);p.add_argument("--candidate",type=Path,required=True)
    a=p.parse_args()
    old,new=[Bits(path,"syna_tcm_testing_0100_check_data") for path in (a.stock,a.candidate)]
    count,failed,examples=0,0,[]
    cases=itertools.chain(((x,y,0,0) for x,y in itertools.product(range(256),repeat=2)),
        itertools.product((0,1,0x55,0xaa,0xff),range(256),(-2147483648,-1,1,123,2147483647),(-1,0,1)))
    for case in cases:
        x,y=old.run_bits(*case),new.run_bits(*case);count+=1
        if x!=y:
            failed+=1
            if len(examples)<3:examples.append(dict(case=case,stock=x,candidate=y))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count,passed=count-failed,match=not failed,examples=examples,
                          device_access=False,scope="All byte pairs and diagnostic bit indices"),indent=2))
    if failed:raise SystemExit(1)
if __name__=="__main__":main()
