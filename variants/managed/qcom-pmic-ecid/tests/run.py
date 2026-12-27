#!/usr/bin/env python3
"""Compile the actual driver functions with a host-side kernel API shim."""
import os
from pathlib import Path
import re
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
source = (HERE.parent / "qcom-pmic-ecid.c").read_text()


def extract(name):
    match = re.search(r"^static (?:int|void) (?:__init |__exit )?" + name + r"\(", source, re.M)
    if not match:
        raise ValueError(name)
    start = match.start()
    opening = source.index("{", match.end())
    depth = 0
    for pos in range(opening, len(source)):
        if source[pos] == "{":
            depth += 1
        elif source[pos] == "}":
            depth -= 1
            if depth == 0:
                return source[start:pos + 1]
    raise ValueError(name)


with tempfile.TemporaryDirectory(prefix="nx809j-ecid-test-") as directory:
    path = Path(directory)
    names = ("store_ecid_info", "pmic_ecid_probe", "pmic_ecid_remove", "qcom_pmic_ecid_init")
    (path / "functions.inc").write_text("\n\n".join(map(extract, names)) + "\n")
    subprocess.run([os.environ.get("CC", "cc"), "-std=c11", "-Wall", "-Wextra",
                    "-Werror", "-Wno-unused-parameter", "-fsanitize=undefined",
                    "-I", str(path), str(HERE / "lifecycle.c"), "-o", str(path / "test")],
                   check=True)
    subprocess.run([str(path / "test")], check=True)
