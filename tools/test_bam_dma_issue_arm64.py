#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare BAM submitted/issued queue transitions with modeled DMA services."""
import argparse
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import struct

from test_bam_dma_descriptors_arm64 import DescriptorModule, CHAN
from test_soc_fan_emulation import MEM


class IssueModule(DescriptorModule):
    def issue(self, case):
        self.setup(case)
        self.u16(CHAN + 0x168, case["head"])
        self.u16(CHAN + 0x16a, case["tail"])
        descriptors = []
        for index in range(case["submitted"] + case["issued"]):
            desc = MEM + 0x5000 + index * 0x1000
            descriptors.append((desc, 0xe0 + 16))
            self.u32(desc + 0xa8, 2)
            self.u16(desc + 0xb0, 0x2000)
            self.u64(desc + 0xb8, desc + 0xe0)
            self.u32(desc + 0xd0, 1)
            self.u64(desc + 0x28, int(case["callback"]))
            for j in range(2):
                self.put(desc + 0xe0 + j * 8, struct.pack("<IHH", 0x10000 + index * 16 + j * 8, 8, 0))
        nodes = [desc + 0x98 for desc, _ in descriptors]
        n = case["submitted"]
        self.links(CHAN + 0xb8, nodes[:n])
        self.links(CHAN + 0xc8, nodes[n:])
        self.invoke("bam_issue_pending", CHAN)
        assert not self.locked
        return self.snapshot(descriptors)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    stock, candidate = (IssueModule(p) for p in (args.stock, args.candidate))
    coverage = Counter()
    for pm, remote, initialized, callback, queue, position in itertools.product(
            (-5, 0, 1), (False, True), (False, True), (False, True),
            ((0, 0), (1, 0), (0, 1), (1, 1), (2, 1)), range(3)):
        size = 32 if remote else 4096
        head, tail = ((0, 0), (1, 0), (2, size - 1))[position]
        case = dict(pm_result=pm, remote=remote, initialized=initialized, callback=callback,
                    head=head, tail=tail, submitted=queue[0], issued=queue[1])
        left, right = stock.issue(case), candidate.issue(case)
        assert left == right, ("issue", case, left[:13], right[:13], left[-1], right[-1])
        submitted, issued, active = stock.walk(CHAN + 0xb8), stock.walk(CHAN + 0xc8), left[12]
        assert not submitted
        events = [event[0] for event in left[-1]]
        if sum(queue) == 0:
            assert "resume" not in events and not issued and not active
            coverage["empty"] += 1
        elif position == 1:
            assert "resume" not in events and issued and not active
            coverage["fifo_busy"] += 1
        elif pm < 0:
            assert "resume" in events and issued and not active
            coverage["resume_failed"] += 1
        else:
            assert "copy" in events and active
            coverage["started"] += 1
        coverage["cases"] += 1
    assert all(coverage[k] for k in ("empty", "fifo_busy", "resume_failed", "started"))
    print(json.dumps(dict(stock_sha256=hashlib.sha256(args.stock.read_bytes()).hexdigest(),
                          candidate_sha256=hashlib.sha256(args.candidate.read_bytes()).hexdigest(),
                          coverage=dict(coverage), differences=0, device_access=False,
                          limitations=["Queue, power management, locks and MMIO are modeled.",
                                       "No physical DMA or concurrent execution is tested."]), indent=2))


if __name__ == "__main__":
    main()
