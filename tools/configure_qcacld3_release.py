#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Set generated release headers in an isolated kernel output to stock vermagic."""
import argparse
from pathlib import Path
import re
import subprocess


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", required=True, type=Path)
    p.add_argument("--kernel-out", required=True, type=Path)
    a = p.parse_args()
    magic = subprocess.check_output(["modinfo", "-F", "vermagic", str(a.stock)], text=True).strip()
    release = magic.split()[0]
    if not re.fullmatch(r"6\.12\.23[-a-zA-Z0-9._+]*", release):
        raise ValueError("Unexpected stock release")
    out = a.kernel_out.resolve()
    files = {out / "include/config/kernel.release": release + "\n",
             out / "include/generated/utsrelease.h": '#define UTS_RELEASE "' + release + '"\n'}
    for path in files:
        if not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(out):
            raise ValueError("Invalid generated release file " + str(path))
    for path, value in files.items():
        path.write_text(value)
    print(release)


if __name__ == "__main__":
    main()
