#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare application firmware setup in the stock and candidate ARM64 modules."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import re
import struct
from test_zte_tpd_buffer_copy import BufferCopy, MEM, STACK, STOP, arm

TCM, DEV, HW = (MEM + n for n in (0x8000, 0x1000, 0x2000))

def put(uc, address, fmt, *values):
    uc.mem_write(address, struct.pack(fmt, *values))

class AppFirmware(BufferCopy):
    extra_stubs = ('syna_tcm_get_app_info', 'syna_tcm_preserve_touch_report_config')

    def service(self, uc, pc, size, ctx):
        name = self.stubs[pc]
        x = [uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(3)]
        result = 0
        if name == '_printk':
            fmt = bytes(uc.mem_read(x[0], 128)).split(b'\0')[0].decode()
            fn = bytes(uc.mem_read(x[1], 64)).split(b'\0')[0].decode()
            self.calls.append((name, fmt, fn, x[2]&0xffffffff if '%02x' in fmt else None))
        elif name == 'syna_tcm_get_app_info':
            self.calls.append((name, x[0], x[1], x[2]&0xffffffff)); result = self.info
        elif name == 'syna_tcm_preserve_touch_report_config':
            self.calls.append((name, x[0], x[1]&0xffffffff)); result = self.preserve
        else:
            raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0, result & 0xffffffffffffffff)

    def run(self, present, sentinel, irq, enabled, mode, delay, info, preserve):
        uc=self.uc; self.calls=[];self.info=info;self.preserve=preserve
        uc.mem_write(TCM,bytes(0x700));uc.mem_write(DEV,bytes(0x240));uc.mem_write(HW,bytes(0x190))
        put(uc,TCM,'<Q',DEV);put(uc,TCM+0x270,'<Q',0xffffffffffffff58 if sentinel else HW)
        put(uc,HW+0xb8,'<iB',irq,enabled);put(uc,DEV+9,'<B',mode);put(uc,DEV+0x20c,'<I',delay)
        for reg,val in ((arm.UC_ARM64_REG_X0,TCM if present else 0),(arm.UC_ARM64_REG_X30,STOP),
                        (arm.UC_ARM64_REG_SP,STACK+0xfff0)):
            uc.reg_write(reg,val)
        uc.emu_start(self.start,STOP,count=2000)
        if uc.reg_read(arm.UC_ARM64_REG_PC)!=STOP:raise ValueError('Did not return')
        return uc.reg_read(arm.UC_ARM64_REG_W0),self.calls

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('stock','candidate'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();old,new=AppFirmware(a.stock,0,'syna_dev_set_up_app_fw'),AppFirmware(a.candidate,0,'syna_dev_set_up_app_fw')
    count=0
    for case in itertools.product((False,True),(False,True),(-1,0,1,42),(0,1,2,3),(0,1,11),(0,25,0xffffffff),(-5,0),(-5,0)):
        x,y=old.run(*case),new.run(*case)
        if x!=y:raise ValueError(f'{case}: {x} != {y}')
        count+=1
    print(json.dumps(dict(stock_sha256=hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                          case_count=count,passed=count,match=True,device_access=False,
                          scope='Firmware setup with mocked application information and report configuration.'),indent=2))
if __name__=='__main__':main()
