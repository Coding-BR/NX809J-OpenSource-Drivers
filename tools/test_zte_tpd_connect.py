#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare touchscreen connection with simulated kernel services and callbacks."""
import argparse
import hashlib
import itertools
import json
import re
import struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_CODE
from test_zte_tpd_buffer_copy import BufferCopy, CODE, MEM, STACK, STUB, STOP, arm

TCM, DEV, HW, INPUT, PARENT, GPIO, QUEUE = (MEM + n for n in (0x8000,0x1000,0x2000,0x3000,0x4000,0x5000,0x6000))
POWER, RESET = STUB + 0xe00, STUB + 0xe10
CALLBACKS = {'syna_dev_process_unexpected_reset': STUB + 0xe40,
             'syna_dev_isr': STUB + 0xe50, 'syna_dev_reflash_startup_work': STUB + 0xe60}

def put(uc, at, fmt, *args):
    uc.mem_write(at, struct.pack(fmt, *args))

def string(uc, at):
    return bytes(uc.mem_read(at, 128)).split(b'\0', 1)[0].decode('ascii')

class Connect(BufferCopy):
    extra_stubs = ('syna_tcm_detect_device', 'syna_dev_set_up_app_fw', 'syna_dev_set_up_input_device',
                   'syna_tcm_switch_fw_mode', 'syna_tcm_get_boot_info', 'syna_tcm_set_report_dispatcher',
                   'syna_request_managed_device', 'gpio_to_desc', 'gpiod_to_irq', 'devm_request_threaded_irq',
                   'input_unregister_device', 'devm_free_irq', 'msleep', 'alloc_workqueue', 'init_timer_key',
                   'delayed_work_timer_fn', 'queue_delayed_work_on')
    def __init__(self, path):
        self.data_symbols = CALLBACKS
        super().__init__(path, 0, 'syna_dev_connect')
        self.callbacks = CALLBACKS.copy()
        with path.open('rb') as f:
            elf = ELFFile(f); syms = elf.get_section_by_name('.symtab')
            selected, = syms.get_symbol_by_name('syna_dev_connect')
            for name in CALLBACKS:
                sym, = syms.get_symbol_by_name(name)
                if sym['st_shndx'] == selected['st_shndx']:
                    self.callbacks[name] = CODE + sym['st_value']
            targets = {CODE + s['st_value']: name for name in self.extra_stubs
                       for s in syms.get_symbol_by_name(name) or []
                       if s['st_shndx'] == selected['st_shndx']}
            for pc in range(self.start, self.start + selected['st_size'], 4):
                word, = struct.unpack('<I', self.uc.mem_read(pc, 4))
                if word == 0xd4304500:
                    self.uc.hook_add(UC_HOOK_CODE, self.trap, begin=pc, end=pc)
                if word & 0xfc000000 != 0x94000000: continue
                delta = word & 0x03ffffff
                if delta & 0x02000000: delta -= 0x04000000
                target = pc + delta * 4
                if target in targets:
                    stub = STUB + 0xc00 + 4 * len(self.stubs)
                    self.stubs[stub] = targets[target]
                    self.uc.mem_write(stub, struct.pack('<I', 0xd65f03c0))
                    self.uc.mem_write(pc, struct.pack('<I', 0x94000000 | (((stub-pc)>>2)&0x03ffffff)))
        for address, prefix in ((POWER,0x5f30282b),(RESET,0x2b3cba1b)):
            put(self.uc, address-4, '<II', prefix, 0xd65f03c0)
            self.uc.hook_add(UC_HOOK_CODE, self.service, begin=address, end=address)

    def trap(self, uc, pc, size, ctx):
        self.trapped = True
        uc.emu_stop()

    def callback_name(self, value):
        return next((name for name, addr in self.callbacks.items() if addr == value), value)

    def service(self, uc, pc, size, ctx):
        x = [uc.reg_read(arm.UC_ARM64_REG_X0+i) for i in range(7)]
        result = 0
        if pc in (POWER, RESET):
            self.calls.append(('power' if pc == POWER else 'reset', x[0], x[1]&0xffffffff) if pc == POWER else ('reset',x[0]))
            result = self.power_result if pc == POWER else 0
        else:
            name = self.stubs[pc]
            if name == '_printk':
                fmt = string(uc,x[0])
                args = []
                for i, kind in enumerate(re.findall(r'%(?:0?\d*)?([dxs])',fmt),1):
                    args.append(string(uc,x[i]) if kind=='s' else x[i]&0xffffffff)
                self.calls.append((name,fmt,tuple(args)))
            elif name == 'syna_tcm_detect_device':
                self.calls.append((name,x[0],x[1]&0xffffffff,x[2]&0xffffffff)); result=self.detect
            elif name == 'syna_dev_set_up_app_fw':
                self.calls.append((name,x[0])); result=self.setup
            elif name == 'syna_dev_set_up_input_device':
                self.calls.append((name,x[0])); result=self.input_result
                if not result: put(uc,TCM+0x3b0,'<Q',INPUT)
            elif name == 'syna_tcm_switch_fw_mode':
                self.calls.append((name,x[0],x[1]&255,x[2]&0xffffffff))
            elif name == 'syna_tcm_get_boot_info':
                self.calls.append((name,x[0],x[1],x[2]&0xffffffff)); result=self.boot
            elif name == 'syna_tcm_set_report_dispatcher':
                self.calls.append((name,x[0],x[1]&255,self.callback_name(x[2]),x[3])); result=self.dispatch
            elif name == 'syna_request_managed_device':
                self.calls.append((name,)); result=PARENT if self.managed else 0
            elif name == 'gpio_to_desc':
                self.calls.append((name,x[0]&0xffffffff)); result=GPIO
            elif name == 'gpiod_to_irq':
                self.calls.append((name,x[0])); result=42
            elif name == 'devm_request_threaded_irq':
                self.calls.append((name,x[0],x[1]&0xffffffff,x[2],self.callback_name(x[3]),x[4],string(uc,x[5]),x[6]))
                result=self.irq_result
            elif name == 'devm_free_irq':
                self.calls.append((name, x[0], x[1] & 0xffffffff, x[2]))
            elif name == 'input_unregister_device':
                self.calls.append((name,x[0]))
            elif name == 'msleep':
                self.calls.append((name,x[0]&0xffffffff))
            elif name == 'alloc_workqueue':
                self.calls.append((name,string(uc,x[0]),x[1]&0xffffffff,x[2]&0xffffffff,string(uc,x[3]))); result=QUEUE
            elif name == 'init_timer_key':
                self.calls.append((name,x[0],self.stubs.get(x[1]),x[2]&0xffffffff,x[3],x[4]))
            elif name == 'queue_delayed_work_on':
                self.calls.append((name,x[0]&0xffffffff,x[1],x[2],x[3]&0xffffffff)); result=1
            else: raise ValueError(name)
        uc.reg_write(arm.UC_ARM64_REG_X0,result&0xffffffffffffffff)

    def run(self, present, connected, power, power_result, reset, mode, detect, setup, input_result,
            boot, dispatch, managed, gpio, irq_result, bad_cfi=None):
        uc=self.uc; self.calls=[]; self.trapped=False
        put(uc, POWER-4, '<I', 0 if bad_cfi == 'power' else 0x5f30282b)
        put(uc, RESET-4, '<I', 0 if bad_cfi == 'reset' else 0x2b3cba1b)
        self.power_result,self.detect,self.setup,self.input_result=power_result,detect,setup,input_result
        self.boot,self.dispatch,self.managed,self.irq_result=boot,dispatch,managed,irq_result
        uc.mem_write(TCM,bytes(0x700));uc.mem_write(DEV,bytes(0x240));uc.mem_write(HW,bytes(0x190))
        put(uc,TCM,'<Q',DEV if present else 0);put(uc,TCM+0x270,'<Q',HW)
        put(uc,TCM+0x582,'<B',connected);put(uc,TCM+0x581,'<B',1)
        put(uc,DEV+9,'<B',mode);put(uc,DEV+0x38,'<II',512,1024);put(uc,DEV+0x1e8,'<I',17)
        put(uc,DEV+0xe1,'<B',0x42)
        put(uc,HW+0xa8,'<i',gpio);put(uc,HW+0xb0,'<Q',0x1234)
        put(uc,HW+0x154,'<I',3);put(uc,HW+0x180,'<QQ',POWER if power else 0,RESET if reset else 0)
        for reg,val in ((arm.UC_ARM64_REG_X0,TCM),(arm.UC_ARM64_REG_X30,STOP),(arm.UC_ARM64_REG_SP,STACK+0xfff0)):
            uc.reg_write(reg,val)
        uc.emu_start(self.start,STOP,count=10000)
        if not self.trapped and uc.reg_read(arm.UC_ARM64_REG_PC)!=STOP: raise ValueError('Did not return')
        mem=bytearray(uc.mem_read(TCM,0x700))
        for off in (0x3d0,0x3d8,0x3e0):
            val,=struct.unpack_from('<Q',mem,off)
            if TCM+0x3c8 <= val < TCM+0x430: val=val-TCM
            elif val == self.callbacks['syna_dev_reflash_startup_work']: val=0x7777
            struct.pack_into('<Q',mem,off,val)
        return (self.trapped,uc.reg_read(arm.UC_ARM64_REG_W0),self.calls.copy(),bytes(mem),bytes(uc.mem_read(HW,0x190)))

def main():
    p=argparse.ArgumentParser();p.add_argument('--stock',type=Path,required=True);p.add_argument('--candidate',type=Path,required=True);a=p.parse_args()
    old,new=Connect(a.stock),Connect(a.candidate)
    base=[True,False,True,0,True,1,0,0,0,0,0,True,5,0]
    cases=[tuple(base)]
    for i,values in enumerate(((False,), (True,), (False,),(-1,), (False,), (0,11,255),(-1,),(-1,),(-1,),(-1,),(-1,),(False,),(-1,),(-1,))):
        for value in values:
            case=base.copy();case[i]=value;cases.append(tuple(case))
    for mode,setup,inp,managed,gpio,irq in itertools.product((1,11,0),(-1,0),(-1,0),(False,True),(-1,5),(-1,0)):
        case=base.copy();case[5]=mode;case[7]=setup;case[8]=inp;case[11:14]=[managed,gpio,irq];cases.append(tuple(case))
    failures=[]
    for case in cases:
        x,y=old.run(*case),new.run(*case)
        if x!=y:
            failures.append((case,x[:3],y[:3], 'state' if x[3:]!=y[3:] else ''))
            if len(failures)>=3: break
    for callback in ('power', 'reset'):
        x,y=old.run(*base,bad_cfi=callback),new.run(*base,bad_cfi=callback)
        if not (x[0] and y[0] and x[2] == y[2]):
            failures.append((callback, x[:3], y[:3], 'CFI trap mismatch'))
    if failures:
        print(json.dumps(failures,indent=2));raise SystemExit(1)
    print(json.dumps({'stock_sha256':hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      'candidate_sha256':hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                      'case_count':len(cases)+2,'passed':len(cases)+2,'match':True,'device_access':False,
                      'scope':'Selected connection branches with mocked power, firmware, IRQ and workqueue services. Queue allocation succeeds. Two invalid callback signatures must trap.'},indent=2))
if __name__=='__main__': main()
