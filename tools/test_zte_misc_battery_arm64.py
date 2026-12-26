#!/usr/bin/env python3
"""Compare battery parameter callbacks in local ARM64 emulation.

The normal kstrtoint stub implements the observed empty-input failure.
Additional injected parse results exercise otherwise unreachable branches.
"""
import argparse
import json
import struct

from unicorn.arm64_const import UC_ARM64_REG_LR, UC_ARM64_REG_PC
from test_zte_misc_arm64 import Machine, X0, X1, X2, MASK, SCRATCH


class BatteryMachine(Machine):
    def __init__(self, path, scenario):
        self.scenario = scenario
        super().__init__(path)

    def on_code(self, uc, address, size, user):
        name = self.hooks.get(address)
        a, b, c = (uc.reg_read(reg) for reg in (X0, X1, X2))
        if name == 'kstrtoint':
            text = self.string(a)
            self.events.append(['kstrtoint', text.decode(), b])
            value = self.scenario.get('resistance')
            if value is None:
                if text:
                    raise ValueError('Expected empty input')
                result = -22
            else:
                # Fault injection only, to exercise the post-parse branches.
                uc.mem_write(c, struct.pack('<I', value & 0xffffffff))
                result = 0
        elif name == 'power_supply_get_by_name':
            self.events.append([name, self.string(a).decode()])
            result = 0 if self.scenario.get('missing') else SCRATCH + 0x1200
        elif name == 'power_supply_get_property':
            self.events.append([name, b])
            uc.mem_write(c, struct.pack('<I', self.scenario.get('capacity', 0) & 0xffffffff))
            result = self.scenario.get('property_error', 0)
        elif name == 'power_supply_put':
            self.events.append([name])
            result = 0
        elif name == 'snprintf' and self.string(c) == b'%2d':
            from unicorn.arm64_const import UC_ARM64_REG_X3
            value = b'%2d' % ((uc.reg_read(UC_ARM64_REG_X3) + (1 << 31)) % (1 << 32) - (1 << 31))
            if b:
                uc.mem_write(a, value[:b - 1] + b'\0')
            result = len(value)
        else:
            return super().on_code(uc, address, size, user)
        uc.reg_write(X0, result & MASK)
        uc.reg_write(UC_ARM64_REG_PC, uc.reg_read(UC_ARM64_REG_LR))


def exercise(path, function, scenario):
    machine = BatteryMachine(path, scenario)
    buffer = machine.put(0x700, bytes(4096))
    result = machine.call(function, buffer, 0)
    return {'return': result, 'buffer': machine.string(buffer).decode(),
            'events': machine.events}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stock', required=True)
    parser.add_argument('--candidate', required=True)
    args = parser.parse_args()
    cases = [('empty_parse', 'battery_module_pack_vendor_get', {})]
    values = {0, 1000000}
    for resistance in (10, 20, 33, 82, 180, 240, 330, 430, 470):
        for percentage in (91, 100, 109):
            threshold = resistance * percentage // 100
            for delta in (-1, 0, 1):
                values.add(max(0, threshold + delta) * 1000)
    for value in sorted(values):
        cases.append((f'injected_{value}', 'battery_module_pack_vendor_get',
                      {'resistance': value}))
    for label, scenario in (
        ('missing', {'missing': True}), ('zero', {'capacity': 0}),
        ('normal', {'capacity': 7500}), ('micro', {'capacity': 7500000}),
        ('property_error', {'property_error': -5}),
    ):
        cases.append((label, 'zte_misc_get_design_capacity', scenario))
    results = {}
    for label, function, scenario in cases:
        stock = exercise(args.stock, function, scenario)
        candidate = exercise(args.candidate, function, scenario)
        results[label] = {'match': stock == candidate, 'stock': stock, 'candidate': candidate}
    match = all(case['match'] for case in results.values())
    print(json.dumps({'match': match, 'cases': results}, indent=2))
    if not match:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
