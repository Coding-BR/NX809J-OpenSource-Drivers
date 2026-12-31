#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare managed allocation and both free implementations in ARM64."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
from test_zte_tpd_buffer_copy import BufferCopy, arm, STACK, STOP, ALLOC

class Memory(BufferCopy):
    def run_mem(self, argument, device, fail, returns):
        uc = self.uc
        self.calls, self.devices, self.device_index, self.fail_alloc = [], (device,), 0, fail
        for reg,val in ((arm.UC_ARM64_REG_X0, argument & 0xffffffffffffffff),
                        (arm.UC_ARM64_REG_X30, STOP), (arm.UC_ARM64_REG_SP, STACK+0xfff0)):
            uc.reg_write(reg,val)
        uc.emu_start(self.start, STOP, count=5000)
        if uc.reg_read(arm.UC_ARM64_REG_PC) != STOP:
            raise ValueError("Memory operation did not return")
        return (uc.reg_read(arm.UC_ARM64_REG_X0) if returns else None, self.calls.copy())

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock",type=Path,required=True)
    p.add_argument("--candidate",type=Path,required=True)
    a=p.parse_args()
    count,failed,examples=0,0,[]
    for stock_name,index,candidate_name,arguments,returns in (
        ("syna_pal_mem_alloc",0,"syna_pal_mem_alloc",(-2147483648,-1,0,1,2,4096,2147483647),True),
        ("syna_pal_mem_free",0,"syna_pal_mem_free",(0,ALLOC),False),
        ("syna_pal_mem_free",1,"syna_pal_mem_free_0",(0,ALLOC),False)):
        old=Memory(a.stock,index,stock_name)
        new=Memory(a.candidate,0,candidate_name)
        for arg,dev,fail in itertools.product(arguments,(False,True),(False,True)):
            x,y=old.run_mem(arg,dev,fail,returns),new.run_mem(arg,dev,fail,returns)
            count+=1
            if x!=y:
                failed+=1
                if len(examples)<4: examples.append(dict(symbol=candidate_name,case=(arg,dev,fail),stock=x,candidate=y))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count,passed=count-failed,match=not failed,examples=examples,
                          device_access=False,scope="Mocked managed device, allocation and free calls"),indent=2))
    if failed: raise SystemExit(1)
if __name__=="__main__":
    main()
