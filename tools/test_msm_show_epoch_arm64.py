#!/usr/bin/env python3
"""Compare successful stock/candidate callbacks in simulated ARM64 execution.

Requires unicorn and pyelftools. No device access or kernel execution.
"""
import argparse
import json
import struct

from elftools.elf.elffile import ELFFile

from unicorn.arm64_const import (UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2,
                                 UC_ARM64_REG_PC, UC_ARM64_REG_LR)
from test_zte_misc_arm64 import Machine, MASK


class EpochMachine(Machine):
    def __init__(self, path, fail=None):
        self.fail = fail
        self.registrations = []
        self.logs = []
        super().__init__(path)

    def on_code(self, uc, address, size, user):
        name = self.hooks.get(address)
        if name is None:
            return
        a, b, c = (uc.reg_read(reg) for reg in
                   (UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2))
        if name == 'tracepoint_probe_register':
            hook = self.hooks.get(a)
            assert hook in ('__tracepoint_android_vh_show_suspend_epoch_val',
                            '__tracepoint_android_vh_show_resume_epoch_val')
            assert c == 0
            self.registrations.append((hook, b))
            result = -12 if self.fail == hook else 0
        elif name == '_printk':
            self.logs.append((self.string(a).decode(), b, c))
            result = 0
        else:
            raise ValueError(f'Unexpected external {name}')
        uc.reg_write(UC_ARM64_REG_X0, result & MASK)
        uc.reg_write(UC_ARM64_REG_PC, uc.reg_read(UC_ARM64_REG_LR))


def success(path, ns, suspend_cycles, resume_cycles):
    m = EpochMachine(path)
    result = m.call('init_module')
    hooks = [name for name, _ in m.registrations]
    assert len(hooks) == 2
    assert [addr for _, addr in m.registrations] == [
        m.symbols['msm_show_suspend_epoch_val'], m.symbols['msm_show_resume_epoch_val']]
    for name, args in [('msm_show_suspend_epoch_val', (0, ns, suspend_cycles)),
                       ('msm_show_resume_epoch_val', (0, resume_cycles))]:
        m.call(name, *args)
    return {'return': result, 'hooks': hooks, 'logs': m.logs}


def callback_types(path):
    with open(path, 'rb') as stream:
        elf = ELFFile(stream)
        symbols = elf.get_section_by_name('.symtab')
        result = {}
        for name in ('msm_show_suspend_epoch_val', 'msm_show_resume_epoch_val'):
            sym = symbols.get_symbol_by_name(name)[0]
            section = elf.get_section(sym['st_shndx'])
            offset = sym['st_value']
            assert offset >= 4
            result[name] = struct.unpack_from('<I', section.data(), offset - 4)[0]
        return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--stock', required=True)
    p.add_argument('--candidate', required=True)
    args = p.parse_args()
    types = callback_types(args.stock)
    assert types == callback_types(args.candidate), "KCFI callback type IDs differ"
    cases = []
    for ns, sc, rc in [(0, 0, 0), (123, 456, 789), ((1 << 64)-1, 1, (1 << 64)-1)]:
        old = success(args.stock, ns, sc, rc)
        new = success(args.candidate, ns, sc, rc)
        assert old == new, (old, new)
        cases.append({'values': [ns, sc, rc], 'match': True})
    suspend = '__tracepoint_android_vh_show_suspend_epoch_val'
    resume = '__tracepoint_android_vh_show_resume_epoch_val'
    m = EpochMachine(args.candidate, suspend)
    assert m.call('init_module') == -12 and len(m.registrations) == 1
    m = EpochMachine(args.candidate, resume)
    assert m.call('init_module') == 0 and len(m.registrations) == 2
    assert any('suspend hook remains active' in msg for msg, _, _ in m.logs)
    print(json.dumps({'callback_kcfi_ids_match': True, 'success_cases': cases, 'candidate_failure_cases_passed': 2,
                      'physical_test': False}, indent=2))


if __name__ == '__main__':
    main()
