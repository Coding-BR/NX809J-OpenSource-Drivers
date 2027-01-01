#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Run the existing FastRPC ARM64 comparisons against a selected build."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

TESTS = ("init", "create", "attach", "session", "attach_session", "cpuinfo",
         "capability", "ioctl", "send", "tx_log", "signal", "trace_wait",
         "wait_interleavings")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "layout", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    if a.output.exists():
        raise SystemExit("Output directory must be new")
    a.output.mkdir(parents=True)
    results = {}
    for name in TESTS:
        suffix = "" if name == "wait_interleavings" else "_arm64"
        script = Path(__file__).resolve().parent / ("test_fastrpc_" + name + suffix + ".py")
        cmd = [sys.executable, str(script), "--stock", str(a.stock), "--candidate", str(a.candidate),
               "--layout", str(a.layout)]
        run = subprocess.run(cmd, capture_output=True, text=True)
        entry = {"exit_code": run.returncode}
        try:
            data = json.loads(run.stdout)
        except json.JSONDecodeError:
            data = None
        if data is not None:
            (a.output / (name + ".json")).write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
        else:
            entry["stdout"] = run.stdout
        if run.stderr:
            entry["stderr"] = run.stderr
        results[name] = entry
        print(name, "passed" if run.returncode == 0 else "failed", flush=True)
    report = {"stock_sha256": sha(a.stock), "candidate_sha256": sha(a.candidate),
              "layout_sha256": sha(a.layout), "results": results,
              "scope": "ARM64 emulation with modeled kernel services. Hardware remains untested."}
    (a.output / "summary.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    if any(r["exit_code"] for r in results.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
