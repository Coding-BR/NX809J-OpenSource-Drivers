#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Summarize the scope of an offline PM8941 power-key reconstruction."""
import argparse
import hashlib
import json
from pathlib import Path
from audit_offline_candidate import run, versions
from compare_ledtrig_functions import inspect
from compare_module_runtime import compare_contents

SOURCE = ("https://github.com/Coding-BR/android_kernel_nubia_sm8850_qwjujube/"
          "blob/efee6f411184886b0fbdaf63fc9db36b3ed96036/"
          "kernel_platform/common/drivers/input/misc/pm8941-pwrkey.c")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("stock", "candidate", "emulation"):
        parser.add_argument("--" + arg, required=True, type=Path)
    a = parser.parse_args()
    old, new = versions(a.stock), versions(a.candidate)
    sf, cf = inspect(a.stock), inspect(a.candidate)
    emu = json.loads(a.emulation.read_text())
    if (emu["stock_sha256"], emu["candidate_sha256"]) != (sha(a.stock), sha(a.candidate)):
        raise ValueError("Emulation refers to different modules")
    metadata = {}
    for key in ("alias", "license", "depends", "vermagic"):
        metadata[key] = [sorted(run("modinfo", "-F", key, str(p)).splitlines())
                         for p in (a.stock, a.candidate)]
    sections = compare_contents(a.stock, a.candidate)
    report = dict(status="REVIEW_REQUIRED", reconstruction_stage="PARTIAL",
                  source_url=SOURCE, stock_sha256=sha(a.stock), candidate_sha256=sha(a.candidate),
                  stock_imports=len(old), candidate_imports=len(new),
                  matching_import_versions=sum(old[n] == new[n] for n in old.keys() & new.keys()),
                  missing_imports={n: old[n] for n in sorted(old.keys() - new.keys())},
                  extra_imports={n: new[n] for n in sorted(new.keys() - old.keys())},
                  differing_import_versions={n: [old[n], new[n]] for n in sorted(old.keys() & new.keys())
                                            if old[n] != new[n]},
                  stock_functions=len(sf), candidate_functions=len(cf),
                  raw_identical_functions=sorted(n for n in sf.keys() & cf.keys()
                                                 if sf[n]["raw_sha256"] == cf[n]["raw_sha256"]),
                  stock_only_functions=sorted(sf.keys() - cf.keys()),
                  candidate_only_functions=sorted(cf.keys() - sf.keys()),
                  differing_content_sections=sorted(n for n, match in sections.items() if not match),
                  metadata=metadata, emulated_cases=emu["passed"], emulated_total=emu["total"],
                  device_access=False, hardware_tested=False, kernel_acceptance_tested=False)
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
