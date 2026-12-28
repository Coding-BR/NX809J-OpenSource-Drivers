#!/usr/bin/env python3
"""Check source-extracted SPSS event handling with simulated completions."""
from pathlib import Path
import subprocess
import tempfile
from test_phy_qcom_eusb2_repeater import extract_function

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/spss-utils/spss_utils.c").read_text()
names = ("spss_wait_for_event", "spss_signal_event", "spss_is_event_signaled")
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp)
    (path / "functions.inc").write_text("\n".join(extract_function(source, n) for n in names))
    subprocess.run(["cc", "-std=gnu11", "-Wall", "-Wextra", "-Werror",
                    "-fsanitize=undefined", "-fno-sanitize-recover=all", "-I", tmp,
                    str(root / "drivers/spss-utils/tests/host_test.c"), "-o", str(path / "test")], check=True)
    subprocess.run([str(path / "test")], check=True)
