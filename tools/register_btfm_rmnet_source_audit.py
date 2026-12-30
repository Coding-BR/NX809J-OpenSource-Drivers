#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Register scoped offline evidence for Bluetooth and RMNET candidates."""
from collections import Counter
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads((ROOT / path).read_text())


def main():
    for module, prefix in (("btfmcodec", "btfmcodec"), ("rmnet_ctl", "rmnet-ctl")):
        audit_path = f"validation/{module}-source-crc-audit.json"
        audit = read(audit_path)
        runtime = read(f"validation/{prefix}-mapped-runtime.json")
        versions = read(f"validation/{prefix}-mapped-versions.json")
        if not runtime["match"] or runtime["stock_sha256"] != audit["stock_sha256"]:
            raise ValueError("Runtime evidence mismatch: " + module)
        if (versions["candidate_sha256"] != runtime["candidate_sha256"] or
                len(versions["imports"]["matching"]) != audit["import_count"] or
                len(audit["matched"]) != audit["import_count"]):
            raise ValueError("Version evidence mismatch: " + module)
        counts = Counter(x["kind"] for x in audit["matched"].values())
        result = {
            "stock_sha256": audit["stock_sha256"],
            "candidate_sha256": runtime["candidate_sha256"],
            "normalized_runtime_match": True,
            "reconstruction_stage": "PARTIAL",
            "provider_counts": dict(counts),
            "module_provider_states": (
                {"rproc_qcom_common": "partial_diagnostic"} if module == "btfmcodec" else
                {"ipam": "partial_diagnostic", "qcom_ipc_logging": "partial_diagnostic"}),
            "source_object_crc_matches": audit["source_object_crc_matches"],
            "type_probe_crc_matches": audit["type_probe_crc_matches"],
            "stock_provider_only": audit["stock_provider_only"],
            "source_crc_audit": audit_path,
            "source_crc_audit_sha256": hashlib.sha256((ROOT / audit_path).read_bytes()).hexdigest(),
            "hardware_tested_this_round": False,
            "loaded_this_round": False,
        }
        path = ROOT / f"validation/{prefix}-source-audit-candidate.json"
        path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
