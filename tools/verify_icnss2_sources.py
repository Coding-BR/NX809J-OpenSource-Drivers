#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify pinned ICNSS2 references and the narrowly adapted candidate."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
ref = root / "references/oneplus-sm8850-icnss2"
driver = root / "drivers/icnss2"
for item in json.loads((ref / "manifest.json").read_text()):
    data = (ref / item["file"]).read_bytes()
    if hashlib.sha256(data).hexdigest() != item["sha256"]:
        raise SystemExit("Reference hash mismatch: " + item["file"])
    if item["role"] != "used":
        continue
    name = item["file"].removeprefix("icnss2/")
    candidate = (driver / name).read_bytes()
    if name == "main.c":
        candidate = candidate.replace(b'#include "genl.h"\n#include "icnss2_compat.h"',
                                      b'#include "genl.h"', 1)
    if name in ("main.c", "qmi.c"):
        candidate = candidate.replace(b'#include "include/linux/soc/qcom/qmi.h"',
                                      b'#include <linux/soc/qcom/qmi.h>', 1)
    if name == "main.h":
        candidate = candidate.replace(b'#define __MAIN_H__\n\n#include "include/linux/soc/qcom/qmi.h"',
                                      b'#define __MAIN_H__', 1)
    if candidate != data:
        raise SystemExit("Unexpected candidate change: " + name)
print("ICNSS2 pinned references and candidate sources verified")
