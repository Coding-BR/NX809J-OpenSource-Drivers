#!/usr/bin/env python3
"""Run the actual RMNET control sources with host-only kernel and IPA stubs."""
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
driver = root / "drivers/rmnet-ctl"
with tempfile.TemporaryDirectory() as temp:
    work = Path(temp)
    linux = work / "include/linux"
    linux.mkdir(parents=True)
    for header in ("debugfs.h", "ipc_logging.h", "version.h", "module.h", "skbuff.h"):
        (linux / header).write_text("/* Host definitions are supplied by host_stubs.h. */\n")
    subprocess.run(["cc", "-std=gnu11", "-Wall", "-Wextra", "-Werror",
                    "-Wno-unused-parameter", "-Wno-unused-function",
                    "-fsanitize=undefined", "-DCONFIG_RMNET_LA_PLATFORM=1",
                    "-I" + str(work / "include"), "-I" + str(driver / "include"),
                    str(driver / "tests/host_test.c"), "-o", str(work / "test")], check=True)
    subprocess.run([str(work / "test")], check=True)
