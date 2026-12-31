#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare input setup, registration failures and callback binding with stock."""
import argparse
import hashlib
import itertools
import json
import re
from pathlib import Path
from elftools.elf.elffile import ELFFile
from test_zte_tpd_static_config import StaticConfig, TCM, put, string_at
from test_zte_tpd_buffer_copy import arm, STACK, STOP, CODE, DEVICE

DEV=TCM+0x3000
PDEV=TCM+0x5000
INPUT=TCM+0x6000

class InputSetup(StaticConfig):
    extra_stubs=("syna_dev_free_input_events","input_unregister_device","syna_request_managed_device",
                 "devm_input_allocate_device","input_set_capability","input_set_abs_params",
                 "input_mt_init_slots","input_register_device","input_free_device","syna_tcm_set_report_dispatcher")
    def __init__(self,path,symbol):
        super().__init__(path,symbol)
        with path.open("rb") as f:
            e=ELFFile(f);s=e.get_section_by_name(".symtab").get_symbol_by_name("syna_dev_process_touch_report")[0]
            self.callback=CODE+s["st_value"]
    def service(self,uc,pc,size,ctx):
        name=self.stubs[pc]
        args=[uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(6)]
        if name=="_printk":
            fmt,fn=string_at(uc,args[0]),string_at(uc,args[1])
            n=len(re.findall(r"%[0-9]*[dxX]",fmt))
            self.calls.append((name,fmt,fn,tuple(v&0xffffffff for v in args[2:2+n])));result=0
        elif name in ("mutex_lock","mutex_unlock","syna_dev_free_input_events","input_unregister_device","input_free_device"):
            self.calls.append((name,args[0]));result=0
        elif name=="syna_request_managed_device":
            self.calls.append((name,self.managed));result=DEVICE if self.managed else 0
        elif name=="devm_input_allocate_device":
            self.calls.append((name,args[0]));result=INPUT if self.allocate else 0
        elif name=="input_set_capability":
            self.calls.append((name,*(v&0xffffffff if i else v for i,v in enumerate(args[:3]))));result=0
        elif name=="input_set_abs_params":
            self.calls.append((name,args[0],*(v&0xffffffff for v in args[1:6])));result=0
        elif name=="input_mt_init_slots":
            self.calls.append((name,args[0],args[1]&0xffffffff,args[2]&0xffffffff));result=self.slots
        elif name=="input_register_device":
            self.calls.append((name,args[0]));result=self.register
        elif name=="syna_tcm_set_report_dispatcher":
            if args[2]!=self.callback:raise ValueError("Unexpected touch callback")
            self.calls.append((name,args[0],args[1]&255,"touch_callback",args[3]));result=self.dispatch
        else:raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0,result&0xffffffffffffffff)

    def run_setup(self,mode,geometry,cached,old_input,managed,allocate,register,dispatch,slots):
        uc=self.uc;self.calls,self.trapped=[],False
        self.managed,self.allocate,self.register,self.dispatch,self.slots=managed,allocate,register,dispatch,slots
        uc.mem_write(TCM,bytes(0x700));uc.mem_write(DEV,bytes(0x100))
        uc.mem_write(PDEV,bytes(0x100));uc.mem_write(INPUT,bytes(0x400))
        put(uc,TCM,"<QQ",DEV,PDEV)
        put(uc,PDEV+0x70,"<Q",TCM+0x4000)
        put(uc,DEV+9,"<B",mode)
        put(uc,DEV+0x10,"<III",*geometry)
        put(uc,TCM+0x3b8,"<III",*cached)
        put(uc,TCM+0x3b0,"<Q",INPUT+0x800 if old_input else 0)
        for reg,val in ((arm.UC_ARM64_REG_X0,TCM),(arm.UC_ARM64_REG_X30,STOP),
                        (arm.UC_ARM64_REG_SP,STACK+0xfff0)):uc.reg_write(reg,val)
        uc.emu_start(self.start,STOP,count=30000)
        if self.trapped or uc.reg_read(arm.UC_ARM64_REG_PC)!=STOP:raise ValueError("Input setup did not return")
        raw=bytearray(uc.mem_read(INPUT,0x400))
        names=tuple(string_at(uc,int.from_bytes(raw[i:i+8],"little")) if any(raw[i:i+8]) else None for i in (0,8))
        raw[:16]=bytes(16)
        return (uc.reg_read(arm.UC_ARM64_REG_X0)&0xffffffff,self.calls.copy(),names,bytes(raw).hex(),
                bytes(uc.mem_read(TCM,0x700)).hex())

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock",type=Path,required=True);p.add_argument("--candidate",type=Path,required=True)
    a=p.parse_args()
    old,new=[InputSetup(path,"syna_dev_set_up_input_device") for path in (a.stock,a.candidate)]
    count,failed,examples=0,0,[]
    for case in itertools.product((0,1,11),((0,0,0),(1,0,1),(1080,2400,10),(1080,2400,11)),
            ((0,0,0),(1080,2400,10),(1080,2400,11)),(False,True),(False,True),(False,True),
            (-5,0),(-5,0),(-5,0)):
        x,y=old.run_setup(*case),new.run_setup(*case);count+=1
        if x!=y:
            failed+=1
            if len(examples)<3:examples.append(dict(case=case,stock=x[:3],candidate=y[:3],
                input_equal=x[3]==y[3],context_equal=x[4]==y[4]))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count,passed=count-failed,match=not failed,examples=examples,
                          device_access=False,scope="Mocked input allocation, capabilities, registration and callback"),indent=2))
    if failed:raise SystemExit(1)
if __name__=="__main__":main()
