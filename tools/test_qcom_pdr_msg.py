#!/usr/bin/env python3
"""Validate the data-only QMI schemas using host-side kernel type shims."""
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]

def main():
    d = ROOT / "drivers/qcom_pdr_msg"
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "test"
        subprocess.run(["cc", "-std=gnu11", "-Wall", "-Wextra", "-Werror",
                        "-fsanitize=undefined", "-I", str(d / "tests/include"),
                        "-I", str(d), str(d / "qcom_pdr_msg.c"),
                        str(d / "tests/host_test.c"), "-o", str(out)], check=True)
        subprocess.run([str(out)], check=True)

if __name__ == "__main__":
    main()
