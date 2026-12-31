#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Check the deliberate null-workqueue safeguard against the stock ARM64 path."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct
from test_zte_tpd_connect import Connect, arm, TCM, DEV, PARENT, INPUT


class QueueFailure(Connect):
    def service(self, uc, pc, size, ctx):
        name = self.stubs.get(pc)
        if name == 'devm_free_irq':
            a, b, c = (uc.reg_read(arm.UC_ARM64_REG_X0 + i) for i in range(3))
            self.calls.append((name, a, b & 0xffffffff, c))
            uc.reg_write(arm.UC_ARM64_REG_X0, 0)
            return
        super().service(uc, pc, size, ctx)
        if name == 'alloc_workqueue':
            uc.reg_write(arm.UC_ARM64_REG_X0, 0)


def main():
    p = argparse.ArgumentParser()
    for name in ('stock', 'candidate'):
        p.add_argument('--' + name, type=Path, required=True)
    args = p.parse_args()
    old, new = QueueFailure(args.stock), QueueFailure(args.candidate)
    count, failures = 0, []
    for mode, dispatch, reset in itertools.product((0, 1, 11), (0, -1), (False, True)):
        case = (True, False, True, 0, reset, mode, 0, 0, 0, 0, dispatch, True, 5, 0)
        stock, candidate = old.run(*case), new.run(*case)
        count += 1
        def split(calls):
            i = next(i for i, entry in enumerate(calls) if entry[0] == 'alloc_workqueue')
            return calls[:i + 1], calls[i + 1:]
        a, b = split(stock[2])
        c, d = split(candidate[2])
        cleanup = [e for e in d if e[0] != '_printk']
        expected = [('devm_free_irq', PARENT, 42, TCM)]
        if dispatch == 0:
            expected.append(('syna_tcm_set_report_dispatcher', DEV, 16, 0, 0))
        if mode == 1:
            expected.append(('input_unregister_device', INPUT))
        # A mocked queue accepts NULL in stock; the real kernel requires a valid queue.
        valid = (a == c and stock[1] == 0 and candidate[1] == 0xfffffff4 and
                 any(e[0] == 'queue_delayed_work_on' and e[2] == 0 for e in b) and
                 not any(e[0] == 'queue_delayed_work_on' for e in d) and
                 cleanup == expected and
                 struct.unpack_from('<Q', candidate[3], 0x430)[0] == 0 and
                 candidate[3][0x57c:0x580] == bytes(4) and candidate[3][0x582] == 0 and
                 candidate[3][0x3b0:0x3b8] == bytes(8) and
                 candidate[4][0xb8:0xbd] == bytes(5))
        if not valid:
            failures.append(dict(mode=mode, dispatch=dispatch, reset=reset,
                                 stock=stock[2], candidate=candidate[2],
                                 return_values=[stock[1], candidate[1]], cleanup=cleanup))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          case_count=count, passed=count-len(failures), match=not failures,
                          device_access=False, failures=failures[:2],
                          scope='Deliberate safety deviation: stock queues a null workqueue; candidate returns ENOMEM and releases IRQ, dispatcher and input.'), indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
