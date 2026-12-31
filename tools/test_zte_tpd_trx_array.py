#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare TRX array bounds and bit checks using the original ARM64 code."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
from test_zte_tpd_trx_bits import Bits
from test_zte_tpd_static_config import DATA, OUTPUT
from test_zte_tpd_buffer_copy import arm, STACK, STOP, CODE
from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE

class Array(Bits):
    def __init__(self,path,symbol):
        super().__init__(path,symbol)
        with path.open("rb") as f:
            elf=ELFFile(f)
            helper=elf.get_section_by_name(".symtab").get_symbol_by_name("syna_tcm_testing_0100_check_data")[0]
            address=CODE+helper["st_value"]
        self.uc.hook_add(UC_HOOK_CODE,self.check_bit,begin=address,end=address)

    def check_bit(self,uc,pc,size,ctx):
        x,y,index=(uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(3))
        a,b=bytes(uc.mem_read(x,1))[0],bytes(uc.mem_read(y,1))[0]
        self.calls.append(("check",x,y,index&0xffffffff,a,b))
        uc.reg_write(arm.UC_ARM64_REG_X0,int(a==b))
        uc.reg_write(arm.UC_ARM64_REG_PC,uc.reg_read(arm.UC_ARM64_REG_X30))

    def run_array(self,present,limit_present,length,limit_size,pattern):
        uc=self.uc;self.calls,self.trapped=[],False
        uc.mem_write(DATA,bytes(range(32)))
        uc.mem_write(OUTPUT,bytes((i^pattern)&255 for i in range(32)))
        for reg,val in ((arm.UC_ARM64_REG_X0,DATA if present else 0),
                        (arm.UC_ARM64_REG_X1,length),(arm.UC_ARM64_REG_X2,OUTPUT if limit_present else 0),
                        (arm.UC_ARM64_REG_X3,limit_size),(arm.UC_ARM64_REG_X30,STOP),
                        (arm.UC_ARM64_REG_SP,STACK+0xfff0)):
            uc.reg_write(reg,val)
        uc.emu_start(self.start,STOP,count=100000)
        if self.trapped or uc.reg_read(arm.UC_ARM64_REG_PC)!=STOP:raise ValueError("Array check did not return")
        return uc.reg_read(arm.UC_ARM64_REG_X0)&255,self.calls.copy()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock",type=Path,required=True);p.add_argument("--candidate",type=Path,required=True)
    a=p.parse_args()
    old,new=[Array(path,"syna_tcm_testing_check_array_data") for path in (a.stock,a.candidate)]
    count,failed,examples=0,0,[]
    for case in itertools.product((False,True),(False,True),(0,1,2,4,8,0x80000000,0xffffffff,0x100000004),
                                  (0,1,4,8,0x100000004),(0,1,0x55,0xff)):
        x,y=old.run_array(*case),new.run_array(*case);count+=1
        if x!=y:
            failed+=1
            if len(examples)<3:examples.append(dict(case=case,stock=x,candidate=y))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count,passed=count-failed,match=not failed,examples=examples,
                          device_access=False,scope="Mocked TRX bit checks and size boundaries"),indent=2))
    if failed:raise SystemExit(1)
if __name__=="__main__":main()
