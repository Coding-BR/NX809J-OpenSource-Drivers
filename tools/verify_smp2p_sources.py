#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify pinned SMP2P inputs and reproduce the scoped source adaptation."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
m = json.loads((root / "references/nx809j-smp2p/sources.json").read_text())
for key in ("source", "header"):
    item = m[key]
    data = (root / item["path"]).read_bytes()
    blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
    if blob != item["git_blob"] or hashlib.sha256(data).hexdigest() != item["sha256"]:
        raise SystemExit("Source mismatch: " + item["path"])
source = (root / m["source"]["path"]).read_text()
assert source.count("#define OPLUS_FEATURE_SENSOR_WAKEUP_TRACE\n") == 1
source = source.replace("#define OPLUS_FEATURE_SENSOR_WAKEUP_TRACE\n", "")
start = source.index("\t\t// #ifdef OPLUS_FEATURE_SENSOR_WAKEUP_INFO")
end = source.index("\n#ifdef CONFIG_OPLUS_FEATURE_STANDBY_NETLINK_SMP2P", start)
source = source[:start] + source[end:]
candidate = (root / "drivers/smp2p/smp2p.c").read_bytes()
if candidate != source.encode() or hashlib.sha256(candidate).hexdigest() != m["candidate_sha256"]:
    raise SystemExit("SMP2P adaptation mismatch")
print("SMP2P source and adaptation verified.")
