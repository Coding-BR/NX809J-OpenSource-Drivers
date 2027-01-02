#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare PMIC GLINK write and unregister paths with modeled services."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

from unicorn import arm64_const as arm
from test_qti_pmic_glink_register_arm64 import (
    Registration, layout_values, PG, CLIENT, NAME, CACHE, MEM, MASK)

RPDEV, ENDPOINT, PAYLOAD = MEM + 0x5000, MEM + 0x5800, MEM + 0x6000


class IO(Registration):
    def service(self, uc, pc, size, ctx):
        name = self.names[pc]
        a, b, c = (self.x(i) for i in range(3))
        if name == "rpmsg_send":
            assert a == ENDPOINT and b == PAYLOAD
            self.events.append(("send", c & 0xffffffff))
            uc.reg_write(arm.UC_ARM64_REG_X0, self.send_result & MASK)
        elif name == "idr_remove":
            assert a == PG + self.off("pmic_glink_dev_client_idr") and b & 0xffffffff == 17
            self.events.append("idr_remove")
            uc.reg_write(arm.UC_ARM64_REG_X0, CLIENT)
        elif name == "__list_del_entry_valid_or_report":
            self.events.append("list_validate")
            uc.reg_write(arm.UC_ARM64_REG_X0, 1)
        elif name == "kfree":
            assert a in (CLIENT, NAME)
            self.events.append(("free", "client" if a == CLIENT else "name"))
            uc.reg_write(arm.UC_ARM64_REG_X0, 0)
        else:
            super().service(uc, pc, size, ctx)

    def setup(self, client, pgdev, name, rpdev, active, log, filt, owner, send_result):
        self.events, self.failure, self.send_result = [], None, send_result
        self.put(MEM, bytes(0x7000))
        self.put(NAME, b"test\0")
        self.u64(CLIENT + self.off("pmic_glink_client_pgdev"), PG if pgdev else 0)
        self.u64(CLIENT + self.off("pmic_glink_client_name"), NAME if name else 0)
        self.u32(CLIENT + self.off("pmic_glink_client_id"), 17)
        self.u64(PG + self.off("pmic_glink_dev_rpdev"), RPDEV if rpdev else 0)
        self.u64(RPDEV + self.off("rpmsg_device_ept"), ENDPOINT)
        self.u32(PG + self.off("pmic_glink_dev_state"), int(active))
        self.byte(PG + self.off("pmic_glink_dev_log_enable"), int(log))
        self.u32(PG + self.off("pmic_glink_dev_log_filter"), filt)
        self.u32(PAYLOAD, owner)
        self.u64(CACHE, CLIENT if client else 0)

    def write_case(self, args, length):
        self.setup(*args)
        client = self.read(CACHE, 8)
        result = self.invoke("pmic_glink_write", client, PAYLOAD, length) & 0xffffffff
        return result, self.events[:]

    def unregister_case(self, present, pgdev, linked):
        self.setup(present, pgdev, True, True, True, False, 0, 0, 0)
        head = PG + self.off("pmic_glink_dev_client_dev_list")
        node = CLIENT + self.off("pmic_glink_client_node")
        self.u64(head, node if linked else head)
        self.u64(head + 8, node if linked else head)
        self.u64(node, head)
        self.u64(node + 8, head)
        result = self.invoke("pmic_glink_unregister_client", CLIENT if present else 0) & 0xffffffff
        return result, self.events[:], (self.read(head, 8), self.read(head + 8, 8))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "layout"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    layout = layout_values(a.layout)
    stock, candidate = IO(a.stock, layout), IO(a.candidate, layout)
    writes = unregisters = 0
    for client, pgdev, name, rpdev, active, log, filt, owner, rc, length in itertools.product(
            (False, True), (False, True), (False, True), (False, True), (False, True),
            (False, True), (7, 65535, 9), (7, 9), (0, -5, -19), (0, 12, 64)):
        args = (client, pgdev, name, rpdev, active, log, filt, owner, rc)
        left, right = stock.write_case(args, length), candidate.write_case(args, length)
        expected = (-19 if not client or not pgdev or not name else -107 if not rpdev or not active else rc)
        assert left == right and left[0] == expected & 0xffffffff, (args, length, left, right, expected)
        writes += 1
    for present, pgdev, linked in itertools.product((False, True), repeat=3):
        left, right = stock.unregister_case(present, pgdev, linked), candidate.unregister_case(present, pgdev, linked)
        assert left == right and left[0] == (-19 if not present or not pgdev else 0) & 0xffffffff, (
            present, pgdev, linked, left, right)
        unregisters += 1
    print(json.dumps({"stock_sha256": hashlib.sha256(a.stock.read_bytes()).hexdigest(),
                      "candidate_sha256": hashlib.sha256(a.candidate.read_bytes()).hexdigest(),
                      "write_cases": writes, "unregister_cases": unregisters, "differences": 0,
                      "scope": "ARM64 write and unregister with modeled transport, IDR, locks and logging. "
                               "Crash-on-error, concurrency and hardware are untested."}, indent=2))


if __name__ == "__main__":
    main()
