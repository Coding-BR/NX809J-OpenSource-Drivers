#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build both watchdog candidates offline and compare their provider CRCs."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "kernel-out", "stock-dir", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--provider-module", type=Path, action="append", default=[])
    a = p.parse_args()
    out = a.output.resolve()
    out.mkdir()
    common = ["--kernel-source", str(a.kernel_source.resolve()), "--kernel-out", str(a.kernel_out.resolve()),
              "--stock-dir", str(a.stock_dir.resolve())]
    core = out / "core"
    soc = out / "soc"
    cmd = [sys.executable, str(ROOT / "tools/build_qcom_wdt_core_diagnostic.py"), *common,
           "--output", str(core)]
    for provider in a.provider_module:
        cmd += ["--provider-module", str(provider.resolve())]
    subprocess.run(cmd, check=True)
    subprocess.run([sys.executable, str(ROOT / "tools/build_qcom_soc_wdt_diagnostic.py"), *common,
                    "--output", str(soc), "--core-module", str(core / "module/qcom_wdt_core.ko")],
                   check=True)
    report = {"scope": "Offline diagnostics only. No device access or installation.",
              "core": json.loads((core / "report.json").read_text()),
              "soc": json.loads((soc / "report.json").read_text())}
    (out / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
