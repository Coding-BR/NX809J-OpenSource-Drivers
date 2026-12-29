#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare QRTR SMD transmit paths with simulated kernel services."""
import argparse
from pathlib import Path
from test_soc_fan_emulation import Module, MEM, MASK, arm

class Qrtr(Module):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a,b,c = (self.x(i) for i in range(3))
        self.events.append(name)
        if name == '__pskb_pull_tail':
            value = 0 if self.pull_fail else MEM + 0x7000
        elif name == 'rpmsg_send':
            assert (a,b,c)==(MEM+0x5000,MEM+0x6000,self.length)
            value = self.send_result
        elif name == 'consume_skb':
            assert a==MEM+0x2000
            value = 0
        elif name in ('sk_skb_reason_drop','kfree_skb_reason','kfree_skb'):
            value = 0
        else:
            raise AssertionError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0,value & MASK)

    def case(self, length, nonlinear, pull_fail, send_result):
        self.events=[]
        self.length,self.pull_fail,self.send_result=length,pull_fail,send_result
        self.u64(MEM+0x1000+0x18,MEM+0x5000)
        self.u32(MEM+0x2000+0x70,length)
        self.u32(MEM+0x2000+0x74,nonlinear)
        self.u64(MEM+0x2000+0xe0,MEM+0x6000)
        rc=self.invoke('qcom_smd_qrtr_send',MEM+0x1000,MEM+0x2000) & 0xffffffff
        return rc,tuple(self.events)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--stock',type=Path,required=True)
    p.add_argument('--candidate',type=Path,required=True)
    args=p.parse_args()
    stock,candidate=Qrtr(args.stock,True),Qrtr(args.candidate,True)
    cases=[(0,0,False,0),(1,0,False,0),(1500,0,False,-5),
           (64,8,False,0),(64,8,False,-22),(64,8,True,0)]
    for case in cases:
        a,b=stock.case(*case),candidate.case(*case)
        assert a==b,(case,a,b)
    print('PASS: 6 simulated QRTR SMD transmit checks')

if __name__=='__main__':main()
