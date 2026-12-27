#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify pinned CoreSight and thermal source inputs."""
import argparse
import hashlib
import json
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--module", choices=("coresight-tgu", "coresight-tpda", "bcl_soc", "qcom-spmi-temp-alarm"), required=True)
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
                    "coresight-tpda": (4, "coresight_tpda"),
                    "bcl_soc": (10, "bcl_soc")}[a.module]
if (root / m["used"][index]["path"]).read_bytes() != (root / "drivers" / directory / (a.module + ".c")).read_bytes():
    raise SystemExit("Implementation differs from pinned source")
if a.module == "bcl_soc":
    header = (root / m["used"][11]["path"]).read_text()
    removed = "\tif (mode == THERMAL_DEVICE_DISABLED && tz->ops.set_trips)\n\t\ttz->ops.set_trips(tz, -INT_MAX, INT_MAX);\n"
    if header.count(removed) != 1:
        raise SystemExit("Unexpected BCL header")
    candidate = (root / "drivers/bcl_soc/thermal_zone_internal.h").read_bytes()
    if candidate != header.replace(removed, "").encode() or hashlib.sha256(candidate).hexdigest() != m["bcl_adapted_header_sha256"]:
        raise SystemExit("BCL header adaptation mismatch")
if a.module in ("qcom-spmi-temp-alarm", "bcl_soc"):
    for item in m["kernel_headers"]:
        verify(a.kernel / item["path"], item)
print("Pinned source inputs verified.")
