#!/usr/bin/env python3
"""Exercise the original regulator-status function with a simulated regulator."""
from pathlib import Path
import subprocess
import tempfile
from test_phy_qcom_eusb2_repeater import extract_function

ROOT = Path(__file__).resolve().parents[1]

def main():
    source = (ROOT / "drivers/btpower/btpower.c").read_text()
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p / "functions.inc").write_text(extract_function(source, "set_pwr_srcs_status"))
        subprocess.run(["cc", "-std=gnu11", "-Wall", "-Wextra", "-Werror",
                        "-fsanitize=undefined", "-I", tmp,
                        str(ROOT / "drivers/btpower/tests/host_test.c"), "-o", str(p / "test")],
                       check=True)
        subprocess.run([str(p / "test")], check=True)

if __name__ == "__main__":
    main()
