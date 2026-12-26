#!/usr/bin/env python3
"""Compare registration interleavings in local ARM64 emulation.

The scheduler pauses a registration immediately before its first table write.
This is a synthetic interleaving, not a kernel concurrency or unload test.
"""
import argparse
import json
import struct

from unicorn import UC_HOOK_MEM_WRITE
from unicorn.arm64_const import UC_ARM64_REG_LR, UC_ARM64_REG_PC, UC_ARM64_REG_SP
from test_zte_misc_arm64 import Machine, X0, X1, MASK, SCRATCH, STACK, STOP, signed32


def setup(path):
    machine = Machine(path)
    name = machine.put(0x100, b'policy_enable\0')
    # Distinct, inert callback and argument addresses identify each owner.
    a = machine.put(0x500, struct.pack('<QQQQQ', name, 0x1110, 0x1120, 0, 0x1130))
    b = machine.put(0x600, struct.pack('<QQQQQ', name, 0x2210, 0x2220, 0, 0x2230))
    return machine, a, b


def invoke(machine, descriptor, stack):
    uc = machine.uc
    uc.reg_write(X0, descriptor)
    uc.reg_write(X1, 0)
    uc.reg_write(UC_ARM64_REG_SP, stack)
    uc.reg_write(UC_ARM64_REG_LR, STOP)
    uc.emu_start(machine.symbols['zte_misc_register_callback'], STOP, count=100000)
    if uc.reg_read(UC_ARM64_REG_PC) != STOP:
        raise RuntimeError('Registration did not return')
    return signed32(uc.reg_read(X0))


def entry(machine):
    # policy_enable is the ninth entry in the original and reconstructed table.
    address = machine.symbols['node_ops_list'] + 8 * 40
    fields = list(struct.unpack('<QQQQQ', machine.uc.mem_read(address, 40)))
    if machine.string(fields[0]) != b'policy_enable':
        raise ValueError('Unexpected registry layout')
    return address, fields


def sequential(path):
    machine, a, b = setup(path)
    first = invoke(machine, a, STACK + 0xf000)
    second = invoke(machine, b, STACK + 0xb000)
    return {'returns': [first, second], 'fields': entry(machine)[1][1:]}


def interleaved(path):
    machine, a, b = setup(path)
    uc = machine.uc
    address, _ = entry(machine)
    paused = {}

    def pause_before_write(engine, access, target, size, value, user):
        if address <= target < address + 40 and not paused:
            paused['pc'] = engine.reg_read(UC_ARM64_REG_PC)
            paused['table'] = bytes(engine.mem_read(address, 40))
            engine.emu_stop()

    hook = uc.hook_add(UC_HOOK_MEM_WRITE, pause_before_write)
    uc.reg_write(X0, a)
    uc.reg_write(X1, 0)
    uc.reg_write(UC_ARM64_REG_SP, STACK + 0xf000)
    uc.reg_write(UC_ARM64_REG_LR, STOP)
    uc.emu_start(machine.symbols['zte_misc_register_callback'], STOP, count=100000)
    uc.hook_del(hook)
    if not paused:
        raise RuntimeError('No table write observed')
    # Some emulators complete the store after the memory hook. Restore the
    # pre-store table and resume at the intercepted instruction.
    uc.mem_write(address, paused['table'])
    uc.reg_write(UC_ARM64_REG_PC, paused['pc'])
    context = uc.context_save()
    second = invoke(machine, b, STACK + 0xb000)
    uc.context_restore(context)
    uc.emu_start(paused['pc'], STOP, count=100000)
    if uc.reg_read(UC_ARM64_REG_PC) != STOP:
        raise RuntimeError('Paused registration did not return')
    first = signed32(uc.reg_read(X0))
    return {'returns': [first, second], 'fields': entry(machine)[1][1:]}


def partial_publication(path):
    machine = Machine(path)
    uc = machine.uc
    address, _ = entry(machine)
    name = machine.put(0x100, b'policy_enable\0')
    callback = machine.stub('test_get')
    uc.mem_write(callback - 4, struct.pack('<I', 0x2990b6e9))
    descriptor = machine.put(0x500, struct.pack('<QQQQQ', name, 0, callback, 0, 0x1130))
    snapshot = {}

    def pause_partial(engine, access, target, size, value, user):
        if address <= target < address + 40 and not snapshot:
            fields = bytes(engine.mem_read(address, 40))
            _, _, get, _, arg = struct.unpack('<QQQQQ', fields)
            if get == callback and arg == 0:
                snapshot['fields'] = fields
                engine.emu_stop()

    hook = uc.hook_add(UC_HOOK_MEM_WRITE, pause_partial)
    uc.reg_write(X0, descriptor)
    uc.reg_write(X1, 0)
    uc.reg_write(UC_ARM64_REG_SP, STACK + 0xf000)
    uc.reg_write(UC_ARM64_REG_LR, STOP)
    uc.emu_start(machine.symbols['zte_misc_register_callback'], STOP, count=100000)
    uc.hook_del(hook)
    if not snapshot:
        return {'partial_state_observed': False}
    # Restore the state at the pause, then read as a second execution context.
    uc.mem_write(address, snapshot['fields'])
    result = machine.call('zte_misc_get_node_val', name)
    return {'partial_state_observed': True, 'read_result': result,
            'callback_events': machine.events, 'expected_arg': 0x1130}


def retired_owner(path):
    machine = Machine(path)
    name = machine.put(0x100, b'policy_enable\0')
    callback = machine.stub('test_get')
    # The simulated callback has the same KCFI prefix used by the harness.
    machine.uc.mem_write(callback - 4, struct.pack('<I', 0x2990b6e9))
    descriptor = machine.put(0x500, struct.pack('<QQQQQ', name, 0, callback, 0, 0x1130))
    registered = machine.call('zte_misc_register_callback', descriptor, 0)
    # No module is unloaded. Treat the owner as retired in the harness and
    # observe whether the registry still attempts to call its stored pointer.
    result = machine.call('zte_misc_get_node_val', name)
    return {'registration': registered, 'read_result': result,
            'callback_invoked_after_simulated_retirement': any(event[0] == 'get' for event in machine.events),
            'events': machine.events}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stock', required=True)
    parser.add_argument('--candidate', required=True)
    args = parser.parse_args()
    results = {}
    for name, test in (('sequential', sequential), ('interleaved', interleaved),
                       ('partial_publication', partial_publication), ('retired_owner', retired_owner)):
        stock, candidate = test(args.stock), test(args.candidate)
        results[name] = {'match': stock == candidate, 'stock': stock, 'candidate': candidate}
    match = all(case['match'] for case in results.values())
    print(json.dumps({'match': match, 'cases': results,
                      'scope': 'Synthetic interleaving only. No kernel unload or device test.'}, indent=2))
    expected = (
        results['sequential']['stock']['returns'] == [0, -14]
        and results['interleaved']['stock']['returns'] == [0, 0]
        and results['partial_publication']['stock'].get('callback_events') == [['get', 0]]
        and results['retired_owner']['stock']['callback_invoked_after_simulated_retirement']
    )
    if not match or not expected:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
