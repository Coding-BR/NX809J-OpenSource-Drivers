#!/usr/bin/env python3
"""Exercise stock consumer callbacks with stock and candidate zte_misc in ARM64 emulation."""
import argparse
import json
import struct

from test_zte_misc_arm64 import Machine, SCRATCH


def exercise(misc, consumer, kind, initial):
    machine = Machine(misc)
    symbols = machine.load_module(consumer, 0x2000000)
    descriptor_name = {'zlog': 'zlog_enable_test_node',
                       'policy': 'demo_charging_policy_node'}[kind]
    descriptor = symbols[descriptor_name]
    name = struct.unpack('<Q', machine.uc.mem_read(descriptor, 8))[0]
    param = machine.put(0x400, struct.pack('<Q', name) + bytes(64))
    private = SCRATCH + 0x2000
    machine.uc.mem_write(private + 0x219, bytes([initial]))
    if kind == 'zlog':
        machine.uc.mem_write(symbols['zlog_enable_test_flag'], struct.pack('<I', initial))
    # Write the existing value to avoid invoking external power/workqueue actions.
    value = machine.put(0x300, str(initial).encode() + b'\0')
    calls = []
    for function, args in [
        ('zte_misc_register_callback', (descriptor, private)),
        ('zte_misc_get_node_val', (name,)),
        ('zte_misc_common_callback_set', (value, param)),
        ('zte_misc_get_node_val', (name,)),
        ('zte_misc_common_callback_get', (SCRATCH + 0x700, param)),
    ]:
        calls.append([function, machine.call(function, *args)])
    return {'node': machine.string(name).decode(), 'calls': calls,
            'buffer': machine.string(SCRATCH + 0x700).decode(),
            'policy_byte': machine.uc.mem_read(private + 0x219, 1)[0],
            'zlog_flag': (struct.unpack('<I', machine.uc.mem_read(
                symbols['zlog_enable_test_flag'], 4))[0] if kind == 'zlog' else None)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stock', required=True)
    parser.add_argument('--candidate', required=True)
    parser.add_argument('--zlog', required=True)
    parser.add_argument('--policy', required=True)
    args = parser.parse_args()
    results = {}
    for kind, path in [('zlog', args.zlog), ('policy', args.policy)]:
        for initial in (0, 1):
            stock = exercise(args.stock, path, kind, initial)
            candidate = exercise(args.candidate, path, kind, initial)
            expected = [0, initial, 0, initial, 1]
            valid = all([call[1] for call in item['calls']] == expected
                        and item['buffer'] == str(initial) for item in (stock, candidate))
            results[f'{kind}_{initial}'] = {
                'match': stock == candidate and valid, 'stock': stock, 'candidate': candidate}
    match = all(result['match'] for result in results.values())
    print(json.dumps({'match': match, 'cases': results}, indent=2))
    if not match:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
