#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify pinned CoreSight and thermal source inputs."""
import argparse
import hashlib
import json
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--module", choices=("coresight-tgu", "coresight-tpda", "qcom-spmi-temp-alarm"), required=True)
p.add_argument("--kernel", type=Path, required=True)
a = p.parse_args()
root = Path(__file__).resolve().parents[1]
m = json.loads((root / "references/nx809j-core-thermal/sources.json").read_text())

def verify(path, item):
    data = path.read_bytes()
    blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
    if blob != item["git_blob"] or hashlib.sha256(data).hexdigest() != item["sha256"]:
        raise SystemExit("Source mismatch: " + str(path))

for item in m["used"]:
    verify(root / item["path"], item)
index, directory = {"coresight-tgu": (0, "coresight_tgu"),
                    "qcom-spmi-temp-alarm": (1, "qcom_spmi_temp_alarm"),
                    "coresight-tpda": (4, "coresight_tpda")}[a.module]
if (root / m["used"][index]["path"]).read_bytes() != (root / "drivers" / directory / (a.module + ".c")).read_bytes():
    raise SystemExit("Implementation differs from pinned source")
if a.module == "qcom-spmi-temp-alarm":
    for item in m["kernel_headers"]:
        verify(a.kernel / item["path"], item)
print("Pinned source inputs verified.")
