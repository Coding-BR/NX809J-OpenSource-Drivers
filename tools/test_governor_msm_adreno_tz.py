#!/usr/bin/env python3
"""Test TZ dispatch with simulated SCM calls."""
from pathlib import Path
import subprocess
import tempfile
from test_phy_qcom_eusb2_repeater import extract_function

ROOT = Path(__file__).resolve().parents[1]

def main():
    directory = ROOT / "drivers/governor_msm_adreno_tz"
    source = (directory / "governor_msm_adreno_tz.c").read_text()
    names = ("__secure_tz_reset_entry2", "__secure_tz_update_entry3")
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p / "functions.inc").write_text("\n\n".join(extract_function(source, n) for n in names))
        subprocess.run(["cc", "-std=gnu11", "-Wall", "-Wextra", "-Werror", "-Wno-unused-parameter",
                        "-fsanitize=undefined", "-I", tmp, str(directory / "tests/host_test.c"),
                        "-o", str(p / "test")], check=True)
        subprocess.run([str(p / "test")], check=True)

if __name__ == "__main__":
    main()
