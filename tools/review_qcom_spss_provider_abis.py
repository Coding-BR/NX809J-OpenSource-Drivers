#!/usr/bin/env python3
"""Compare locally generated Kbuild symbol versions with the original SPSS imports."""
import argparse
import hashlib
import json
from pathlib import Path
import re

from audit_stock_provider_abis import ROOT, read_versions

GROUPS = {
    "qcom_aoss": ("qmp_send", "qmp_get"),
    "qcom-scm": ("qcom_scm_is_available", "qcom_scm_pas_auth_and_reset",
                 "qcom_scm_pas_shutdown", "qcom_scm_assign_mem"),
    "mdt_loader": ("qcom_mdt_load",),
}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock", type=Path, required=True)
    p.add_argument("--generated", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    import csv
    with (ROOT / "inventory/vendor_dlkm.csv").open(newline="") as stream:
        expected_sha = next(r["sha256"] for r in csv.DictReader(stream) if r["file"] == "qcom_spss.ko")
    if hashlib.sha256(a.stock.read_bytes()).hexdigest() != expected_sha:
        raise ValueError("Original qcom_spss SHA-256 mismatch")
    stock = read_versions(a.stock, "--show-modversions")
    results = {}
    a.output.mkdir(exist_ok=False, parents=True)
    for group, names in GROUPS.items():
        path = a.generated / (group + ".all.symver")
        lines = path.read_text().splitlines()
        versions = {}
        for line in lines:
            match = re.fullmatch(r"#SYMVER\s+(\S+)\s+(0x[0-9a-fA-F]+)", line)
            if not match or match[1] in versions:
                raise ValueError("Invalid generated version: " + line)
            versions[match[1]] = f"0x{int(match[2], 16):08x}"
        if set(versions) != set(names):
            raise ValueError(f"Unexpected generated symbol set for {group}")
        matched = []
        for name in names:
            actual, expected = versions[name], stock[name]
            results[name] = {"provider_source": group, "compiled_crc": actual,
                             "stock_import_crc": expected, "match": actual == expected}
            if actual == expected:
                matched.append(f"#SYMVER {name} {actual}\n")
        (a.output / (group + ".symver")).write_text("".join(matched))
    report = {"stock_sha256": expected_sha, "scope": "Compiled provider symbol versions only",
              "matching": sum(v["match"] for v in results.values()), "total": len(results),
              "symbols": results,
              "limitation": "Matching CRCs do not prove runtime behavior or actual device provider ownership."}
    (a.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(f"Compiled provider CRC matches: {report['matching']}/{report['total']}")


if __name__ == "__main__":
    main()
