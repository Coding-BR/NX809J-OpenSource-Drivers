#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the selected ARM64 channel-width handler with synthetic netlink input."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path
import struct

from test_qcacld3_mac_arm64 import Emulator, MEM, STACK, STOP, MASK, arm

SERVICES = {"memset", "__hdd_objmgr_get_vdev_by_user", "__hdd_objmgr_put_vdev_by_user",
            "ucfg_mlme_get_update_chan_width_allowed", "__nla_parse",
            "hdd_nl80211_chwidth_to_chwidth", "hdd_update_channel_width",
            "qdf_trace_msg", "do_trace_netlink_extack", "__stack_chk_fail"}
WIDTH, LINK_ID, LINKS = 63, 99, 100


def attribute(kind, value, nested=False):
    size = 4 + len(value)
    return struct.pack("<HH", size, kind | (0x8000 if nested else 0)) + value + bytes((-size) % 4)


def link(width=0, link_id=1, extra=None):
    attrs = b""
    if width is not None:
        attrs += attribute(WIDTH, bytes([width]))
    if link_id is not None:
        attrs += attribute(LINK_ID, bytes([link_id]))
    if extra is not None:
        attrs += (attribute(extra, b"", nested=True) if extra == 132
                  else attribute(extra, b"\x01"))
    return attribute(1, attrs, nested=True)


class WidthEmulator(Emulator):
    def __init__(self, path):
        super().__init__(path, function="hdd_set_channel_width", helpers=(), services=SERVICES)

    def hook(self, uc, pc, size, _):
        if any(lo <= pc < hi for lo, hi in self.ranges) or pc == STOP:
            return
        name = self.names.get(pc)
        if name is None:
            raise ValueError(f"Unexpected code at {pc:x}")
        a, b, c, d = (self.x(i) for i in range(4))
        result = 0
        if name == "memset":
            self.put(a, bytes([b & 255]) * c)
            result = a
        elif name == "__hdd_objmgr_get_vdev_by_user":
            result = 0 if self.case.get("no_vdev") else MEM + 0x3000
        elif name == "__hdd_objmgr_put_vdev_by_user":
            self.events.append({"service": "put_vdev"})
        elif name == "ucfg_mlme_get_update_chan_width_allowed":
            self.put(b, bytes([self.case.get("allowed", 1)]))
        elif name == "hdd_nl80211_chwidth_to_chwidth":
            # Only width 0 and an invalid value are used by the test vectors.
            result = 0 if a == 0 else -22
        elif name == "__nla_parse":
            # Model the strict checks for the attribute types used in these vectors.
            self.events.append({"service": "parse", "max_type": b})
            self.put(a, bytes((b + 1) * 8))
            pos, end = c, c + d
            while pos + 4 <= end:
                length, raw_kind = self.read(pos, 2), self.read(pos + 2, 2)
                kind = raw_kind & 0x3fff
                if length < 4 or pos + length > end or kind > b:
                    result = (-22) & MASK
                    break
                if (kind not in (WIDTH, LINK_ID, 132, 136, 137) or
                    (kind == 132 and not raw_kind & 0x8000) or
                    (kind != 132 and (raw_kind & 0x8000 or length != 5))):
                    result = (-22) & MASK
                    break
                self.u64(a + kind * 8, pos)
                pos += (length + 3) & ~3
            if pos != end:
                result = (-22) & MASK
        elif name == "hdd_update_channel_width":
            self.events.append({"service": "update", "width": b & 0xffffffff,
                                "bonding": c & 0xffffffff, "link_id": d & 0xffffffff,
                                "restore": self.x(4) & 0xffffffff})
        elif name in ("qdf_trace_msg", "do_trace_netlink_extack"):
            pass
        elif name == "__stack_chk_fail":
            raise AssertionError("Stack canary failure")
        else:
            raise ValueError("Unexpected service " + str(name))
        uc.reg_write(arm.UC_ARM64_REG_X0, result & MASK)
        uc.reg_write(arm.UC_ARM64_REG_PC, uc.reg_read(arm.UC_ARM64_REG_X30))

    def run_case(self, case):
        self.case, self.events = case, []
        self.put(MEM, bytes(0x10000))
        self.put(STACK, bytes(0x4000))
        self.u64(MEM + 0x3000 + 0xd8, MEM + 0x4000)
        self.u64(MEM + 0x4000 + 0x50, MEM + 0x5000)
        self.u64(MEM + 0x8000 + 0x710, 0x123456789abcdef0)
        if "width" in case:
            ptr = MEM + 0x6000
            self.put(ptr, attribute(WIDTH, bytes([case["width"]])))
            self.u64(MEM + 0x1000 + WIDTH * 8, ptr)
        if "links" in case:
            ptr = MEM + 0x7000
            self.put(ptr, attribute(LINKS, b"".join(case["links"]), nested=True))
            self.u64(MEM + 0x1000 + LINKS * 8, ptr)
        for reg, value in ((arm.UC_ARM64_REG_X0, MEM + 0x2000),
                           (arm.UC_ARM64_REG_X1, MEM + 0x1000),
                           (arm.UC_ARM64_REG_X30, STOP),
                           (arm.UC_ARM64_REG_SP, STACK + 0x3ff0)):
            self.uc.reg_write(reg, value)
        self.uc.emu_start(self.start, STOP, count=50000)
        assert self.uc.reg_read(arm.UC_ARM64_REG_PC) == STOP
        status = self.x(0) & 0xffffffff
        return {"status": status if status < 0x80000000 else status - 0x100000000,
                "events": self.events}


def digest(path):
    with path.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--candidate", type=Path, required=True)
    a = p.parse_args()
    cases = {"non_mlo_valid": {"width": 0}, "non_mlo_invalid": {"width": 255},
             "missing_width": {}, "no_vdev": {"no_vdev": True},
             "disabled": {"allowed": 0}, "mlo_valid": {"links": [link()]},
             "mlo_missing_width": {"links": [link(width=None)]},
             "mlo_missing_id": {"links": [link(link_id=None)]},
             "mlo_invalid_width": {"links": [link(width=255)]},
             "mlo_invalid_id": {"links": [link(link_id=16)]},
             "mlo_two_links": {"links": [link(link_id=1), link(link_id=2)]},
             "mlo_empty": {"links": []},
             "mlo_extra_132": {"links": [link(extra=132)]},
             "mlo_extra_133": {"links": [link(extra=133)]},
             "mlo_extra_136": {"links": [link(extra=136)]},
             "mlo_extra_137": {"links": [link(extra=137)]},
             "mlo_extra_138": {"links": [link(extra=138)]}}
    stock, candidate = WidthEmulator(a.stock), WidthEmulator(a.candidate)
    results = {}
    for name, case in cases.items():
        s, c = stock.run_case(case), candidate.run_case(case)
        def behavior(observation):
            return {"status": observation["status"], "events": [
                {"service": "parse"} if e["service"] == "parse" else e
                for e in observation["events"]]}
        results[name] = {"stock": s, "candidate": c, "match": s == c,
                         "behavior_match": behavior(s) == behavior(c)}
    print(json.dumps({"scope": "ARM64 handler only; services and strict netlink parsing are mocked.",
                      "stock_sha256": digest(a.stock), "candidate_sha256": digest(a.candidate),
                      "matching_cases": sum(v["match"] for v in results.values()),
                      "behavior_matching_cases": sum(v["behavior_match"] for v in results.values()),
                      "total_cases": len(results), "cases": results}, indent=2))


if __name__ == "__main__":
    main()
