#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify shutdown forwards the platform device to removal."""
import argparse
import hashlib
import json
from pathlib import Path
from test_zte_tpd_static_config import StaticConfig, TCM
from test_zte_tpd_buffer_copy import arm, STACK, STOP

class Shutdown(StaticConfig):
    extra_stubs=("syna_dev_remove",)
    def service(self,uc,pc,size,ctx):
        name=self.stubs[pc]
        if name!="syna_dev_remove":raise ValueError(name)
        self.calls.append((name,uc.reg_read(arm.UC_ARM64_REG_X0)))
        uc.reg_write(arm.UC_ARM64_REG_X0,0)
    def run(self,pdev):
        uc=self.uc;self.calls,self.trapped=[],False
        for reg,val in ((arm.UC_ARM64_REG_X0,pdev),(arm.UC_ARM64_REG_X30,STOP),
                        (arm.UC_ARM64_REG_SP,STACK+0xfff0)):uc.reg_write(reg,val)
        uc.emu_start(self.start,STOP,count=5000)
        if self.trapped or uc.reg_read(arm.UC_ARM64_REG_PC)!=STOP:raise ValueError("Shutdown did not return")
        return self.calls.copy()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock",type=Path,required=True);p.add_argument("--candidate",type=Path,required=True)
    a=p.parse_args()
    old,new=[Shutdown(path,"syna_dev_shutdown") for path in (a.stock,a.candidate)]
    cases=(0,TCM,TCM+8)
    match=all(old.run(x)==new.run(x)==[("syna_dev_remove",x)] for x in cases)
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=len(cases),passed=len(cases) if match else 0,match=match,
                          device_access=False,scope="Mocked removal forwarding"),indent=2))
    if not match:raise SystemExit(1)
if __name__=="__main__":main()
