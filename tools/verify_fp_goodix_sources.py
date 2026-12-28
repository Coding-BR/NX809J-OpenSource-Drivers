#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify the pinned Goodix reconstruction and the local header adaptation."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
ref, driver = root / "references/coding-br-fp-goodix", root / "drivers/fp_goodix"
for item in json.loads((ref / "manifest.json").read_text()):
    data = (ref / item["file"]).read_bytes()
    if hashlib.sha256(data).hexdigest() != item["sha256"]:
        raise SystemExit("Reference hash mismatch: " + item["file"])
    if item["file"] == "fp_goodix_internal.h":
        data = data.replace(b"<linux/soc/qcom/panel_event_notifier.h>",
                            b'"panel_event_notifier.h"')
    if (driver / item["file"]).read_bytes() != data:
        raise SystemExit("Unexpected candidate change: " + item["file"])
if (driver / "panel_event_notifier.h").read_bytes() != (
        root / "drivers/panel_event_notifier/panel_event_notifier.h").read_bytes():
    raise SystemExit("Panel header changed")
print("Goodix pinned references and candidate sources verified")
