#!/usr/bin/env python3
"""Test the candidate's actual shutdown retry function on the host."""
import os
from pathlib import Path
import re
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
driver = root / "drivers/q6v5-pas-reconstructed"
source = (driver / "qcom_q6v5_pas.c").read_text()
start = source.index("static int adsp_shutdown_poll_decrypt(")
end = source.index("\n}", start) + 2
delay = re.search(r"#define\s+ADSP_DECRYPT_SHUTDOWN_DELAY_MS\s+(\d+)", source)
if not delay or delay.group(1) != "100":
    raise SystemExit("Review the test's delay constant")
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp)
    (path / "shutdown_impl.h").write_text(source[start:end] + "\n")
    subprocess.run([os.environ.get("CC", "cc"), "-std=gnu11", "-Wall", "-Werror",
                    "-I" + tmp, str(driver / "tests/shutdown_test.c"), "-o", str(path / "test")],
                   check=True)
    subprocess.run([str(path / "test")], check=True)
