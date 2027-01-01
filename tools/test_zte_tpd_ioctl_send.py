#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare send-message ioctl framing with a mocked TouchComm command."""
import argparse, hashlib, itertools, json, struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from unicorn import arm64_const as arm
from test_zte_tpd_ioctls import Ioctl, SYN, TCM, USER, PARAM, CONFIG
from test_zte_tpd_gestures import TEXT, BSS

RESPONSE = SYN + 0x7000

class SendIoctl(Ioctl):
    def __init__(self, path):
        super().__init__(path)
        with path.open('rb') as stream:
            elf = ELFFile(stream); syms = elf.get_section_by_name('.symtab')
            command, = syms.get_symbol_by_name('syna_tcm_send_command')
            addr = TEXT + command['st_value']
            header = syms.get_symbol_by_name('qword_31700')
            self.header = BSS + header[0]['st_value'] if header else BSS+0x870
        self.uc.hook_add(UC_HOOK_CODE, self.command, begin=addr, end=addr)
        start, _ = self.fn[self.functions[0]]
        self.uc.hook_add(UC_HOOK_CODE, self.setup, begin=start, end=start)

    def setup(self, uc, pc, size, ctx):
        uc.mem_write(self.header, struct.pack('<Q', (self.prefix & 0xffffffff) << 32))
        uc.mem_write(TCM+0x382, b'\x42\x43')
        uc.mem_write(TCM+0x385, b'\x5a')
        uc.mem_write(USER, struct.pack('<IIQ', 5, self.capacity, PARAM))
        uc.mem_write(PARAM, bytes((0x42, self.declared, 0, 0x11, 0x22))+bytes(27))
        uc.mem_write(CONFIG, bytes(64))
        uc.mem_write(RESPONSE, bytes(range(32)))
        self.last_mutex = 0

    def command(self, uc, pc, size, ctx):
        x=[uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(7)]
        data, capacity, length = struct.unpack('<QII', uc.mem_read(x[5],16))
        self.calls.append(('command', x[0]-TCM, x[1], bytes(uc.mem_read(x[2], x[3])).hex(),
                           x[3], x[6], data, capacity, length,
                           self.last_mutex == x[5]+0x10))
        uc.mem_write(x[4], bytes((self.code,)))
        uc.mem_write(x[5], struct.pack('<QII', RESPONSE if self.length else 0,
                                      self.length, self.length))
        uc.reg_write(arm.UC_ARM64_REG_X0, self.command_result & 0xffffffffffffffff)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def service(self, uc, pc, size, ctx):
        name=self.stubs.get(pc)
        x,y,n=(uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(3))
        if name in ('_mutex_init','__mutex_init'):
            self.last_mutex=x
            uc.mem_write(x, bytes(0x30))
            uc.reg_write(arm.UC_ARM64_REG_X0, 0)
        elif name == 'memcpy':
            if n: uc.mem_write(x, bytes(uc.mem_read(y,n)))
            uc.reg_write(arm.UC_ARM64_REG_X0,x)
        elif name == 'devm_kfree':
            self.calls.append(('free', 'response' if y==RESPONSE else 'buffer' if y==CONFIG else hex(y)))
            uc.reg_write(arm.UC_ARM64_REG_X0,0)
        else:
            super().service(uc,pc,size,ctx)

    def run_send(self, prefix, capacity, declared, length, result):
        self.prefix,self.capacity,self.declared,self.length,self.command_result=prefix,capacity,declared,length,result
        self.code=1
        out=self.run(22,0,True,0,1,(0,0),(8,16))
        return out, bytes(self.uc.mem_read(CONFIG,64)).hex()

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ('stock','candidate'): ap.add_argument('--'+name, type=Path, required=True)
    args=ap.parse_args()
    a,b=SendIoctl(args.stock),SendIoctl(args.candidate)
    count, failures, calls=0,[],0
    for case in itertools.product((0,2,3),(5,8,16),(0,2,8),(0,1,3,8),(0,-5)):
        x,y=a.run_send(*case),b.run_send(*case); count+=1
        calls+=sum(c[0]=='command' for c in x[0][1])
        if x!=y:
            failures.append(dict(case=case, stock_calls=x[0][1], candidate_calls=y[0][1],
                                 result=[x[0][0],y[0][0]], buffer_matches=x[1]==y[1]))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          case_count=count,passed=count-len(failures),match=not failures and calls>0,
                          commands_exercised=calls,failures=failures[:5],device_access=False,
                          scope='Send-message ioctl with mocked command and user copies'),indent=2))
    if failures or not calls: raise SystemExit(1)

if __name__=='__main__': main()
