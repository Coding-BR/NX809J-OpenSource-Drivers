#!/usr/bin/env python3
"""Check source-extracted IPCLITE FIFO operations with simulated memory."""
from pathlib import Path
import subprocess
import tempfile
from test_phy_qcom_eusb2_repeater import extract_function

root = Path(__file__).resolve().parents[1]
source = (root / "drivers/ipclite/ipclite.c").read_text()
names = ("ipcmem_rx_avail", "ipcmem_rx_peak", "ipcmem_tx_avail", "ipcmem_tx_write_one")
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp)
    (path / "functions.inc").write_text("\n".join(extract_function(source, n) for n in names))
    subprocess.run(["cc", "-std=gnu11", "-Wall", "-Wextra", "-Werror",
                    "-fsanitize=undefined", "-fno-sanitize-recover=all", "-I", tmp,
                    str(root / "drivers/ipclite/tests/host_test.c"), "-o", str(path / "test")], check=True)
    subprocess.run([str(path / "test")], check=True)
