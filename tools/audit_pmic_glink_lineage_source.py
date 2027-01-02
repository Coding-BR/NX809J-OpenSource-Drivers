#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the pinned Lineage PMIC API with the NX809J source candidate."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references/lineage-sm8550-pmic-glink-review"


def main():
    manifest = json.loads((REF / "sources.json").read_text())
    for name, entry in manifest["files"].items():
        if hashlib.sha256((REF / name).read_bytes()).hexdigest() != entry["sha256"]:
            raise SystemExit("Source hash mismatch: " + name)
    old = (REF / "pmic_glink.c").read_text()
    current = (ROOT / "drivers/qti-pmic-glink/qti_pmic_glink.c").read_text()
    old_header = (REF / "pmic_glink.h").read_text()
    current_header = (ROOT / "drivers/qti-pmic-glink/include/linux/soc/qcom/qti_pmic_glink.h").read_text()

    def registration(text):
        start = text.index("struct pmic_glink_client *pmic_glink_register_client(")
        return text[start:text.index("EXPORT_SYMBOL(pmic_glink_register_client);", start)]

    def api(text):
        return text[text.index("#include <linux/types.h>"):]

    result = {
        "revision": manifest["revision"],
        "registration_source_identical": registration(old) == registration(current),
        "header_api_identical_after_guard": api(old_header) == api(current_header),
        "scope": "Text comparison only. The older driver differs in other functions, aliases and error handling. No CRC or hardware equivalence is established.",
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
