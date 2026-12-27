#!/usr/bin/env python3
"""Test SLIM FM port classification for all byte-valued inputs."""
from pathlib import Path
import re
import subprocess
import tempfile
from test_phy_qcom_eusb2_repeater import extract_function

ROOT = Path(__file__).resolve().parents[1]

def main():
    directory = ROOT / "drivers/btfm_slim_codec"
    source = (directory / "btfm_slim_slave.c").read_text()
    header = (directory / "btfm_slim_slave.h").read_text()
    names = ("SLAVE_SB_PGD_PORT_TX1_FM", "SLAVE_SB_PGD_PORT_TX2_FM",
             "CHRKVER3_SB_PGD_PORT_TX1_FM", "CHRKVER3_SB_PGD_PORT_TX2_FM")
    definitions = [re.search(r"^#define\s+" + name + r"\s+[^\n]+", header, re.M).group() for name in names]
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p / "function.inc").write_text("\n".join(definitions) + "\n" + extract_function(source, "is_fm_port"))
        subprocess.run(["cc", "-std=gnu11", "-Wall", "-Wextra", "-Werror", "-fsanitize=undefined",
                        "-I", tmp, str(directory / "tests/host_test.c"), "-o", str(p / "test")], check=True)
        subprocess.run([str(p / "test")], check=True)

if __name__ == "__main__":
    main()
