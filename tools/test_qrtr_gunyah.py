#!/usr/bin/env python3
"""Run host-only tests of the candidate's actual FIFO functions."""
import os
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
driver = root / "drivers/qrtr-gunyah-reconstructed"
source = (driver / "gunyah.c").read_text()
start = source.index("static size_t gunyah_rx_avail(")
end = source.index("static size_t gunyah_sg_copy_toio(", start)
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp)
    (path / "ring_impl.h").write_text(source[start:end])
    subprocess.run([os.environ.get("CC", "cc"), "-std=gnu11", "-Wall", "-Werror",
                    "-I" + tmp, str(driver / "tests/ring_test.c"), "-o", str(path / "test")],
                   check=True)
    subprocess.run([str(path / "test")], check=True)
