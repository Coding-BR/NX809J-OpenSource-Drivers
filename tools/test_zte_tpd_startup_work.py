#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare startup work orchestration with mocked firmware and power services."""
import argparse
import hashlib
import itertools
import json
import re
from pathlib import Path
from test_zte_tpd_static_config import StaticConfig, TCM, put, string_at
from test_zte_tpd_buffer_copy import arm, STACK, STOP

class Worker(StaticConfig):
    extra_stubs=("wait_for_completion_timeout","pm_stay_awake","pm_relax","syna_dev_do_reflash",
        "syna_dev_set_up_app_fw","syna_dev_set_up_input_device","syna_tpd_register_fw_class",
        "syna_dev_set_screen_on_fp_mode","syna_dev_set_tp_report_rate")
    def service(self,uc,pc,size,ctx):
        name=self.stubs[pc]
        args=[uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(4)]
        if name=="_printk":
            fmt,fn=string_at(uc,args[0]),string_at(uc,args[1])
            n=len(re.findall(r"%[0-9]*[dxX]",fmt))
            self.calls.append((name,fmt,fn,tuple(v&0xffffffff for v in args[2:2+n])))
            result=0
        else:
            argc={"wait_for_completion_timeout":2,"pm_stay_awake":1,"pm_relax":1,
                  "syna_dev_do_reflash":2,"syna_dev_set_up_app_fw":1,
                  "syna_dev_set_up_input_device":1,"syna_tpd_register_fw_class":1,
                  "syna_dev_set_screen_on_fp_mode":2,"syna_dev_set_tp_report_rate":3}[name]
            vals=tuple(args[:argc])
            if name=="syna_dev_do_reflash":vals=(vals[0],vals[1]&255)
            if name in ("syna_dev_set_screen_on_fp_mode","syna_dev_set_tp_report_rate"):
                vals=(vals[0],*(v&0xffffffff for v in vals[1:]))
            self.calls.append((name,*vals))
            result=self.results.get(name,0)
        uc.reg_write(arm.UC_ARM64_REG_X0,result&0xffffffffffffffff)
    def run_work(self,ready,results,rate):
        uc=self.uc;self.calls,self.trapped,self.results=[],False,results
        uc.mem_write(TCM,bytes(0x800))
        put(uc,TCM+8,"<Q",TCM+0x1800)
        put(uc,TCM+0x583,"<B",ready)
        put(uc,TCM+0x5f8,"<I",rate)
        for reg,val in ((arm.UC_ARM64_REG_X0,TCM+0x3c8),(arm.UC_ARM64_REG_X30,STOP),
                        (arm.UC_ARM64_REG_SP,STACK+0xfff0)):
            uc.reg_write(reg,val)
        uc.emu_start(self.start,STOP,count=10000)
        if self.trapped or uc.reg_read(arm.UC_ARM64_REG_PC)!=STOP:raise ValueError("Worker did not return")
        return self.calls.copy(),bytes(uc.mem_read(TCM,0x800)).hex()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock",type=Path,required=True);p.add_argument("--candidate",type=Path,required=True)
    a=p.parse_args()
    old,new=[Worker(path,"syna_dev_reflash_startup_work") for path in (a.stock,a.candidate)]
    count,failed,examples=0,0,[]
    for ready,fail,screen,rate,report in itertools.product((0,1,2,3,255),range(4),(-22,0,7),
                                                           (0,120,0xffffffff),(-5,0,7)):
        results={"wait_for_completion_timeout":0,"syna_dev_do_reflash":-5 if fail==1 else 0,
                 "syna_dev_set_up_app_fw":-5 if fail==2 else 0,
                 "syna_dev_set_up_input_device":-5 if fail==3 else 0,
                 "syna_dev_set_screen_on_fp_mode":screen,"syna_dev_set_tp_report_rate":report}
        x,y=old.run_work(ready,results,rate),new.run_work(ready,results,rate);count+=1
        if x!=y:
            failed+=1
            if len(examples)<3:examples.append(dict(case=(ready,fail,screen,rate,report),stock=x[0],candidate=y[0]))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count,passed=count-failed,match=not failed,examples=examples,
                          device_access=False,scope="Mocked firmware startup, input registration and power balancing"),indent=2))
    if failed:raise SystemExit(1)
if __name__=="__main__":main()
