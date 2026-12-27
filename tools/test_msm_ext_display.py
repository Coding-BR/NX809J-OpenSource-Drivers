#!/usr/bin/env python3
"""Test external display interface validation with simulated inputs."""
from pathlib import Path
import subprocess
import tempfile
from test_phy_qcom_eusb2_repeater import extract_function

ROOT = Path(__file__).resolve().parents[1]

def main():
    source = (ROOT / "drivers/msm_ext_display/msm_ext_display.c").read_text()
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p / "function.inc").write_text(extract_function(source, "msm_ext_disp_validate_intf"))
        subprocess.run(["cc", "-std=gnu11", "-Wall", "-Wextra", "-Werror", "-fsanitize=undefined",
                        "-I", tmp, str(ROOT / "drivers/msm_ext_display/tests/host_test.c"),
                        "-o", str(p / "test")], check=True)
        subprocess.run([str(p / "test")], check=True)

if __name__ == "__main__":
    main()
