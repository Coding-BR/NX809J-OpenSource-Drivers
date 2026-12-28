#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Summarize the offline resume-IRQ build and its scoped tests."""
import argparse
import hashlib
import json
from pathlib import Path

from audit_offline_candidate import versions
from compare_ledtrig_functions import inspect

SOURCE = ("https://github.com/realme-kernel-opensource/realme_GT7pro-AndroidB-kernel-source/"
          "blob/c541ad761d9881c3f17b0e66ff404b74aaa4dd1e/drivers/irqchip/msm_show_resume_irq.c")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "report-dir"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    hashes = [hashlib.sha256(x.read_bytes()).hexdigest() for x in (a.stock, a.candidate)]
    emu = json.loads((a.report_dir / "emulation.json").read_text())
    life = json.loads((a.report_dir / "lifecycle.json").read_text())
    abi = json.loads((a.report_dir / "abi-probe.json").read_text())
    runtime = json.loads((a.report_dir / "compare_module_runtime.json").read_text())
    assert [emu["stock_sha256"], emu["candidate_sha256"]] == hashes
    assert life["candidate_sha256"] == hashes[1]
    assert [runtime["stock_sha256"], runtime["candidate_sha256"]] == hashes
    old, new = versions(a.stock), versions(a.candidate)
    sf, cf = inspect(a.stock), inspect(a.candidate)
    result = dict(status="REVIEW_REQUIRED", reconstruction_stage="PARTIAL", source_url=SOURCE,
                  stock_sha256=hashes[0], candidate_sha256=hashes[1],
                  stock_functions=len(sf), candidate_functions=len(cf),
                  matching_raw_functions=sum(sf[n]["raw_sha256"] == cf[n]["raw_sha256"]
                                             for n in sf.keys() & cf.keys()),
                  stock_imports=len(old), candidate_imports=len(new),
                  matching_import_crcs=sum(new.get(n) == crc for n, crc in old.items()),
                  stock_only_imports=sorted(old.keys() - new.keys()),
                  candidate_only_imports=sorted(new.keys() - old.keys()),
                  crc_differences={n: [old[n], new[n]] for n in sorted(old.keys() & new.keys())
                                   if old[n] != new[n]},
                  normalized_runtime_match=runtime["match"], emulated_cases=emu["passed"],
                  emulated_total=emu["total"], candidate_lifecycle_cases=life["passed"],
                  tracepoint_srcu_origin=abi["tracepoint_srcu_origin"], device_access=False,
                  kernel_acceptance_tested=False,
                  limitations=["tracepoint_srcu CRC inferred locally unless independently supplied",
                               "Probe and teardown intentionally differ from stock",
                               "Physical MMIO, tracepoint concurrency and uevent delivery are untested"])
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
