#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compile the candidate update control flow with host-side service stubs."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "variants/nx809j-aw9620x-port/aw9620x.c"


def function(source, signature):
    start = source.index(signature)
    brace = source.index("{", start)
    depth = 0
    for pos in range(brace, len(source)):
        if source[pos] == "{":
            depth += 1
        elif source[pos] == "}":
            depth -= 1
            if not depth:
                return source[start:pos + 1]
    raise ValueError("Unterminated function: " + signature)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    source = SOURCE.read_text()
    signatures = ("static noinline int32_t aw9620x_check_nvr_chipid(",
                  "static int32_t aw9620x_recover_boot(",
                  "static void aw9620x_update_work(")
    code = "\n\n".join(function(source, s) for s in signatures) + "\n"
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder / "candidate_flow.inc").write_text(code)
        subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", "-Werror",
                        "-Dnoinline=", "-I", str(folder),
                        str(ROOT / "tools/aw9620x_update_flow_harness.c"),
                        "-o", str(folder / "test")], check=True)
        count = int(subprocess.check_output([str(folder / "test")], text=True))
    report = {"cases": count, "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
              "scope": "Host-compiled candidate control flow with stubbed services. Expected paths are based on stock update_work review; hardware and kernel scheduling are not tested."}
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
