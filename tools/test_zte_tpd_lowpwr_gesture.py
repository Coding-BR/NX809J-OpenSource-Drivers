#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare low-power gesture state changes with mocked IRQ and firmware calls."""
import argparse
import hashlib
import itertools
import json
import re
from pathlib import Path
from test_zte_tpd_static_config import StaticConfig, TCM, put, string_at
from test_zte_tpd_buffer_copy import arm, STACK, STOP

class Gesture(StaticConfig):
    extra_stubs = ("irq_set_irq_wake", "syna_tcm_set_dynamic_config")

    def service(self,uc,pc,size,ctx):
        name=self.stubs[pc]
        args=[uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(5)]
        if name=="_printk":
            fmt,fn=string_at(uc,args[0]),string_at(uc,args[1])
            spec=re.findall(r"%[0-9]*[sdxX]",fmt)[1:]
            vals=tuple(string_at(uc,args[i+2]) if f.endswith("s") else args[i+2]&0xffffffff
                       for i,f in enumerate(spec))
            self.calls.append((name,fmt,fn,vals));result=0
        elif name=="irq_set_irq_wake":
            self.calls.append((name,args[0]&0xffffffff,args[1]&0xffffffff));result=-1
        elif name=="syna_tcm_set_dynamic_config":
            self.calls.append((name,args[0],args[1]&255,args[2]&65535,args[3]&0xffffffff))
            result=self.results[min(self.index,len(self.results)-1)];self.index+=1
        else:raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0,result & 0xffffffffffffffff)

    def run_gesture(self,available,wake,enable,config,results,delay):
        uc=self.uc;self.calls,self.trapped,self.results,self.index=[],False,results,0
        uc.mem_write(TCM,bytes(0x2400))
        put(uc,TCM,"<QQ",TCM+0x1800,0)
        put(uc,TCM+0x270,"<Q",TCM+0x1000)
        put(uc,TCM+0x1000+0xb8,"<I",42)
        put(uc,TCM+0x2f4,"<B",wake)
        put(uc,TCM+0x581,"<B",available)
        for offset,value in zip((0x5b0,0x5b8,0x5c4),config):put(uc,TCM+offset,"<I",value)
        for reg,val in ((arm.UC_ARM64_REG_X0,TCM),(arm.UC_ARM64_REG_X1,enable),
                        (arm.UC_ARM64_REG_X2,delay),(arm.UC_ARM64_REG_X30,STOP),
                        (arm.UC_ARM64_REG_SP,STACK+0xfff0)):
            uc.reg_write(reg,val)
        uc.emu_start(self.start,STOP,count=10000)
        if self.trapped or uc.reg_read(arm.UC_ARM64_REG_PC)!=STOP:raise ValueError("Gesture did not return")
        return uc.reg_read(arm.UC_ARM64_REG_X0)&0xffffffff,self.calls.copy(),bytes(uc.mem_read(TCM,0x600)).hex()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock",type=Path,required=True);p.add_argument("--candidate",type=Path,required=True)
    a=p.parse_args()
    old,new=[Gesture(path,"syna_dev_enable_lowpwr_gesture") for path in (a.stock,a.candidate)]
    count,failed,examples=0,0,[]
    for case in itertools.product((0,1,2),(0,1,2,255),(0,1,2,3,255),
            ((0,0,0),(1,1,2),(7,1,0xff),(0xffffffff,0xffffffff,0xffffffff)),
            ((0,0,0),(-22,0,0),(0,-5,0),(0,0,-241),(7,7,7)),(0,7)):
        x,y=old.run_gesture(*case),new.run_gesture(*case);count+=1
        if x!=y:
            failed+=1
            if len(examples)<3:examples.append(dict(case=case,stock=x[:2],candidate=y[:2]))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count,passed=count-failed,match=not failed,examples=examples,
                          device_access=False,scope="Mocked IRQ wake, firmware commands and state transitions"),indent=2))
    if failed:raise SystemExit(1)
if __name__=="__main__":main()
