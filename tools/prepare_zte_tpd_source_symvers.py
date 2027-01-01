#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Prepare a restricted diagnostic link table from audited source CRCs."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("candidate", "diagnostic", "output", "report"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    if sha(a.diagnostic) != "a2b130c9f29dace4c5420196a0f23a542ea6ebe9a0755db489ceafaf1ffa8e70":
        raise SystemExit("Unexpected diagnostic symbol metadata")
    audit = json.loads((ROOT / "validation/zte-tpd-device-source-crcs-20270101.json").read_text())
    power = json.loads((ROOT / "validation/zte-tpd-device-power-crcs-20270101.json").read_text())
    if sha(a.candidate) != power["candidate_sha256"] or audit["unverified"]:
        raise SystemExit("Unexpected candidate or incomplete source audit")
    imports = {n: c for c, n in (line.split() for line in subprocess.check_output(
        ["modprobe", "--show-modversions", str(a.candidate)], text=True).splitlines())}
    sources = {n: (v["crc"], "vmlinux") for n, v in audit["kernel"].items()}
    for name, row in audit["modules"].items():
        if name in sources:
            raise SystemExit("Duplicate provider: " + name)
        sources[name] = (row["crc"], row["provider"])
    for name, crc in power["generated_crcs"].items():
        if name in sources:
            raise SystemExit("Duplicate power import: " + name)
        sources[name] = (crc, "vmlinux")
    if {n: c for n, (c, _) in sources.items()} != imports:
        raise SystemExit("Source CRCs do not cover the candidate's exact imports")
    table = {}
    for line in a.diagnostic.read_text().splitlines():
        fields = line.split("\t")
        if len(fields) >= 5 and fields[1] in sources:
            if fields[1] in table:
                raise SystemExit("Duplicate diagnostic symbol: " + fields[1])
            table[fields[1]] = fields
    rows = []
    for name, (crc, owner) in sorted(sources.items()):
        fields = table.get(name)
        if not fields or fields[0].lower() != crc:
            raise SystemExit("Diagnostic metadata CRC differs: " + name)
        fields[0], fields[2] = crc, owner
        if name.startswith("power_supply_"):
            fields[3] = "EXPORT_SYMBOL_GPL"
        rows.append("\t".join(fields))
    a.output.write_text("\n".join(rows) + "\n")
    report = {"candidate_reference_sha256": sha(a.candidate), "source_imports": len(sources),
              "kernel_imports": len(audit["kernel"]) + len(power["generated_crcs"]),
              "module_imports": len(audit["modules"]), "table_sha256": sha(a.output),
              "diagnostic_sha256": sha(a.diagnostic),
              "scope": "CRCs and provider ownership audited. Export class and namespace use diagnostic metadata. "
                       "This table is for diagnostic linking, with no device installation."}
    a.report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(f"Prepared {len(sources)} source-verified import versions")


if __name__ == "__main__":
    main()
