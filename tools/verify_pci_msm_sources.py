#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify pinned PCIe references and the narrowly adapted candidate."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
ref = root / "references/oneplus-sm8850-pci-msm"
driver = root / "drivers/pci-msm-drv"
for item in json.loads((ref / "manifest.json").read_text()):
    data = (ref / item["file"]).read_bytes()
    if hashlib.sha256(data).hexdigest() != item["sha256"]:
        raise SystemExit("Reference hash mismatch: " + item["file"])
    if item["role"] != "used":
        continue
    candidate = (driver / item["file"]).read_bytes()
    if item["file"] == "pci-msm.c":
        data = data.replace(b"#include <linux/remoteproc/qcom_rproc.h>",
                            b'#include "include/linux/remoteproc/qcom_rproc.h"')
        assert data.count(b"DMA_BIT_MASK(64)") == 2
        data = data.replace(b"DMA_BIT_MASK(64)", b"(~0ULL)")
    if candidate != data:
        raise SystemExit("Unexpected candidate change: " + item["file"])
print("PCIe pinned references and candidate sources verified")
