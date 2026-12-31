#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare frame-data control with mocked dynamic configuration."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
from test_zte_tpd_static_config import StaticConfig, TCM, put
from test_zte_tpd_buffer_copy import arm, STACK, STOP

class Frame(StaticConfig):
    extra_stubs = ("syna_tcm_set_dynamic_config",)
    def service(self,uc,pc,size,ctx):
        name=self.stubs[pc]
        if name=="syna_tcm_set_dynamic_config":
            args=tuple(uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(4))
            self.calls.append((name,*args))
            uc.reg_write(arm.UC_ARM64_REG_X0,self.result & 0xffffffffffffffff)
        else:
            super().service(uc,pc,size,ctx)
    def run_frame(self,present,inner,value,delay,result):
        uc=self.uc;self.calls,self.result,self.trapped=[],result,False
        uc.mem_write(TCM,bytes(0x100))
        put(uc,TCM,"<Q",TCM+0x80 if inner else 0)
        for reg,val in ((arm.UC_ARM64_REG_X0,TCM if present else 0),
                        (arm.UC_ARM64_REG_X1,value & 0xffffffffffffffff),
                        (arm.UC_ARM64_REG_X2,delay),(arm.UC_ARM64_REG_X30,STOP),
                        (arm.UC_ARM64_REG_SP,STACK+0xfff0)):
            uc.reg_write(reg,val)
        uc.emu_start(self.start,STOP,count=5000)
        if self.trapped or uc.reg_read(arm.UC_ARM64_REG_PC)!=STOP: raise ValueError("Frame control did not return")
        return uc.reg_read(arm.UC_ARM64_REG_X0)&0xffffffff,self.calls.copy(),bytes(uc.mem_read(TCM,0x100)).hex()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock",type=Path,required=True);p.add_argument("--candidate",type=Path,required=True)
    a=p.parse_args()
    old,new=[Frame(path,"syna_dev_get_frame_data") for path in (a.stock,a.candidate)]
    count,failed,examples=0,0,[]
    for case in itertools.product((False,True),(False,True),(-2147483648,-1,0,1,2147483647),
                                  (0,1,0xffffffff),(-241,-22,0,7)):
        x,y=old.run_frame(*case),new.run_frame(*case);count+=1
        if x!=y:
            failed+=1
            if len(examples)<4:examples.append(dict(case=case,stock=x[:2],candidate=y[:2]))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count,passed=count-failed,match=not failed,examples=examples,
                          device_access=False,scope="Mocked dynamic configuration and error propagation"),indent=2))
    if failed:raise SystemExit(1)
if __name__=="__main__":main()
