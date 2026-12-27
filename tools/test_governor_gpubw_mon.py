#!/usr/bin/env python3
"""Test selected GPU bandwidth hint logic using simulated inputs."""
from pathlib import Path
import re
import subprocess
import tempfile
from test_phy_qcom_eusb2_repeater import extract_function

ROOT = Path(__file__).resolve().parents[1]

def main():
    directory = ROOT / "drivers/governor_gpubw_mon"
    source = (directory / "governor_gpubw_mon.c").read_text()
    header = (directory / "msm_adreno_devfreq.h").read_text()
    constants = []
    for text, names in [(source, ("TARGET", "CAP", "WAIT_THRESHOLD")),
                        (header, ("BUSMON_FLAG_FAST_HINT", "BUSMON_FLAG_SUPER_FAST_HINT", "BUSMON_FLAG_SLOW_HINT"))]:
        for name in names:
            constants.append(re.search(r"^#define\s+" + name + r"\s+[^\n]+", text, re.M).group())
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p / "functions.inc").write_text("\n".join(constants) + "\n" +
            "\n\n".join(extract_function(source, n) for n in ("_update_cutoff", "generate_hint")))
        subprocess.run(["cc", "-std=gnu11", "-Wall", "-Wextra", "-Werror", "-Wno-sign-compare",
                        "-fsanitize=undefined", "-I", tmp, str(directory / "tests/host_test.c"),
                        "-o", str(p / "test")], check=True)
        subprocess.run([str(p / "test")], check=True)

if __name__ == "__main__":
    main()
