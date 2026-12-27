#!/usr/bin/env python3
"""Exercise protection-domain service registration with simulated calls."""
from pathlib import Path
import subprocess
import tempfile
from test_phy_qcom_eusb2_repeater import extract_function

ROOT = Path(__file__).resolve().parents[1]

def main():
    source = (ROOT / "drivers/qcom_pd_mapper/qcom_pd_mapper.c").read_text()
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p / "functions.inc").write_text(extract_function(source, "qcom_pdm_add_domain"))
        subprocess.run(["cc", "-std=gnu11", "-Wall", "-Wextra", "-Werror",
                        "-fsanitize=undefined", "-I", tmp,
                        str(ROOT / "drivers/qcom_pd_mapper/tests/host_test.c"),
                        "-o", str(p / "test")], check=True)
        subprocess.run([str(p / "test")], check=True)

if __name__ == "__main__":
    main()
