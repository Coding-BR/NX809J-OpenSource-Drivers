#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare device removal with mocked workqueues, notifications and resources."""
import argparse
import hashlib
import itertools
import json
import re
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import UcError
from test_zte_tpd_static_config import StaticConfig, TCM, put, string_at
from test_zte_tpd_buffer_copy import arm, STACK, STOP, DEVICE

GLOBAL=0x900000
PDEV=TCM+0x5000
class Remove(StaticConfig):
    data_symbols={"active_panel":GLOBAL}
    extra_stubs=("cancel_work_sync","__flush_workqueue","destroy_workqueue","panel_event_notifier_unregister",
                 "syna_sysfs_remove_dir","syna_cdev_remove","syna_dev_disconnect","syna_request_managed_device",
                 "devm_kfree","kfree","syna_tcm_remove_device")
    def __init__(self,path,symbol):
        super().__init__(path,symbol)
        self.uc.mem_map(GLOBAL,0x1000)
        with path.open("rb") as f:
            elf=ELFFile(f);sym=(elf.get_section_by_name(".symtab").get_symbol_by_name("active_panel") or [None])[0]
            self.active=GLOBAL
            if sym and isinstance(sym["st_shndx"],int):
                section=elf.get_section(sym["st_shndx"]).name
                self.active={".bss":0x700000,".data":0x800000}[section]+sym["st_value"]
    def service(self,uc,pc,size,ctx):
        name=self.stubs[pc]
        args=[uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(3)]
        if name=="_printk":
            fmt,fn=string_at(uc,args[0]),string_at(uc,args[1])
            n=len(re.findall(r"%[0-9]*[dxX]",fmt))
            self.calls.append((name,fmt,fn,tuple(v&0xffffffff for v in args[2:2+n])));result=0
        elif name=="syna_request_managed_device":
            present=self.devices[min(self.index,len(self.devices)-1)];self.index+=1
            self.calls.append((name,present));result=DEVICE if present else 0
        else:
            argc={"cancel_work_sync":1,"__flush_workqueue":1,"destroy_workqueue":1,
                  "panel_event_notifier_unregister":1,"syna_sysfs_remove_dir":1,"syna_cdev_remove":1,
                  "syna_dev_disconnect":1,"devm_kfree":2,"kfree":1,"syna_tcm_remove_device":1}[name]
            self.calls.append((name,*args[:argc]));result=0
        uc.reg_write(arm.UC_ARM64_REG_X0,result)
    def run_remove(self,present,panel,cookie,managed,depth,buffer,devices):
        uc=self.uc;self.calls,self.trapped,self.devices,self.index=[],False,devices,0
        uc.mem_write(TCM,bytes(0x700));uc.mem_write(PDEV,bytes(0x100))
        put(uc,self.active,"<Q",int(panel))
        put(uc,PDEV+0xa8,"<Q",TCM if present else 0)
        put(uc,TCM,"<Q",TCM+0x3000)
        put(uc,TCM+0x2a8,"<QII",TCM+0x3100 if buffer else 0,9,7)
        put(uc,TCM+0x2e8,"<B",depth)
        put(uc,TCM+0x460,"<Q",TCM+0x3200 if buffer else 0)
        put(uc,TCM+0x548,"<Q",TCM+0x3300)
        put(uc,TCM+0x550,"<Q",TCM+0x3400 if cookie else 0)
        put(uc,TCM+0x5a8,"<Q",TCM+0x3500 if managed else 0)
        for reg,val in ((arm.UC_ARM64_REG_X0,PDEV),(arm.UC_ARM64_REG_X30,STOP),
                        (arm.UC_ARM64_REG_SP,STACK+0xfff0)):
            uc.reg_write(reg,val)
        uc.emu_start(self.start,STOP,count=10000)
        if self.trapped or uc.reg_read(arm.UC_ARM64_REG_PC)!=STOP:raise ValueError("Remove did not return")
        return self.calls.copy(),bytes(uc.mem_read(TCM,0x700)).hex()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock",type=Path,required=True);p.add_argument("--candidate",type=Path,required=True)
    a=p.parse_args()
    old,new=[Remove(path,"syna_dev_remove") for path in (a.stock,a.candidate)]
    count,failed,examples=0,0,[]
    for case in itertools.product((True,),(False,True),(False,True),(False,True),(0,1,255),
                                  (False,True),((False,False),(False,True),(True,False),(True,True))):
        x,y=old.run_remove(*case),new.run_remove(*case);count+=1
        if x!=y:
            failed+=1
            if len(examples)<3:examples.append(dict(case=case,stock=x[0],candidate=y[0]))
    stock_null_fault=False
    try:
        old.run_remove(False,False,False,False,0,False,(False,False))
    except UcError:
        stock_null_fault=True
    guarded=new.run_remove(False,False,False,False,0,False,(False,False))
    null_guard=stock_null_fault and len(guarded[0])==1 and "Invalid handle" in guarded[0][0][1]
    print(json.dumps(dict(null_handle_guard=dict(candidate_returns=null_guard,stock_emulator_fault=stock_null_fault),
                          stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count,passed=count-failed,match=not failed,examples=examples,
                          device_access=False,scope="Mocked teardown ordering, resource release and failure branches"),indent=2))
    if failed or not null_guard:raise SystemExit(1)
if __name__=="__main__":main()
