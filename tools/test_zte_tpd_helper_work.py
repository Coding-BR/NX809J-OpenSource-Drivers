#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare helper work with mocked boot information, queue and CFI callback."""
import argparse
import hashlib
import itertools
import json
import re
from pathlib import Path
from test_zte_tpd_static_config import StaticConfig, TCM, CALLBACK, put, string_at
from test_zte_tpd_buffer_copy import arm, STACK, STOP

DEV=TCM+0x3000
class Helper(StaticConfig):
    extra_stubs=("syna_tcm_get_boot_info","queue_delayed_work_on")
    def service(self,uc,pc,size,ctx):
        args=[uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(4)]
        if pc==CALLBACK:
            self.calls.append(("set_up_app_fw",args[0]));result=0
        else:
            name=self.stubs[pc]
            if name=="_printk":
                fmt,fn=string_at(uc,args[0]),string_at(uc,args[1])
                n=len(re.findall(r"%[0-9]*[dxX]",fmt))
                self.calls.append((name,fmt,fn,tuple(v&0xffffffff for v in args[2:2+n])))
                if self.change_on_log and "Bad app status" in fmt:put(uc,DEV+9,"<B",11)
                result=0
            elif name=="syna_tcm_get_boot_info":
                self.calls.append((name,args[0],args[1],args[2]&0xffffffff))
                if self.next_mode is not None:put(uc,DEV+9,"<B",self.next_mode)
                result=self.boot_result
            elif name=="queue_delayed_work_on":
                self.calls.append((name,args[0]&0xffffffff,args[1],args[2],args[3]&0xffffffff))
                result=1
            else:raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0,result&0xffffffffffffffff)

    def run_helper(self,pending,mode,status,next_mode,boot_result,cfi,change_on_log):
        uc=self.uc;self.calls,self.trapped=[],False
        self.next_mode,self.boot_result,self.change_on_log=next_mode,boot_result,change_on_log
        uc.mem_write(TCM,bytes(0x700));uc.mem_write(DEV,bytes(0x100))
        put(uc,TCM,"<Q",DEV);put(uc,TCM+0x430,"<Q",TCM+0x4000)
        put(uc,TCM+0x520,"<I",pending);put(uc,TCM+0x6b8,"<Q",CALLBACK)
        put(uc,CALLBACK-4,"<I",0xae20471c if cfi else 0)
        put(uc,DEV+9,"<B",mode);put(uc,DEV+0xb2,"<H",status)
        put(uc,DEV+0xe1,"<B",0x42);put(uc,DEV+0xe9,"<B",0x13)
        for reg,val in ((arm.UC_ARM64_REG_X0,TCM+0x528),(arm.UC_ARM64_REG_X30,STOP),
                        (arm.UC_ARM64_REG_SP,STACK+0xfff0)):
            uc.reg_write(reg,val)
        uc.emu_start(self.start,STOP,count=10000)
        if not self.trapped and uc.reg_read(arm.UC_ARM64_REG_PC)!=STOP:raise ValueError("Helper did not return")
        return self.trapped,self.calls.copy(),bytes(uc.mem_read(TCM,0x700)).hex(),bytes(uc.mem_read(DEV,0x100)).hex()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock",type=Path,required=True);p.add_argument("--candidate",type=Path,required=True)
    a=p.parse_args()
    old,new=[Helper(path,"syna_dev_helper_work") for path in (a.stock,a.candidate)]
    count,failed,examples=0,0,[]
    for case in itertools.product((0,1,2,0x101),(0,1,11,255),(0,1,0xffff),
                                  (None,1,11),(-5,0),(False,True),(False,True)):
        x,y=old.run_helper(*case),new.run_helper(*case);count+=1
        if x!=y:
            failed+=1
            if len(examples)<3:examples.append(dict(case=case,stock=x[:2],candidate=y[:2]))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count,passed=count-failed,match=not failed,examples=examples,
                          device_access=False,scope="Mocked boot information, requeue, status and CFI callback"),indent=2))
    if failed:raise SystemExit(1)
if __name__=="__main__":main()
