#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Audit Bluetooth and RMNET imports using compiled sources and IPA evidence."""
import argparse
import json
from pathlib import Path
from audit_pci_msm_source_crcs import ROOT, REPORTS, audit, sha

TARGETS = {
    "btfmcodec": "dc1b07362b8437e43c095eb102fe2be801d5fc442da5e1d855021db509756d78",
    "rmnet_ctl": "a8a9abf6dfea23aa5c94705ea9e8cb14aef1a1e3b9c915f99fc4ba0e7632167c",
}
MANIFEST = "references/nx809j-btfm-rmnet-kernel-probe/sources.json"


def collect(stock_dir, module):
    kernel_report = f"validation/{module}-kernel-abis.json"
    kernel = json.loads((ROOT / kernel_report).read_text())
    if (kernel["stock_sha256"] != TARGETS[module] or
            kernel["source_manifest_sha256"] != sha((ROOT / MANIFEST).read_bytes())):
        raise ValueError("Kernel report identity or manifest mismatch")
    result = audit(stock_dir / (module + ".ko"), TARGETS[module],
                   (*REPORTS, kernel_report), {kernel_report: MANIFEST})
    if module == "rmnet_ctl":
        probe_path = "validation/rmnet-ipa-type-probe.json"
        probe = json.loads((ROOT / probe_path).read_text())
        if (probe["consumer_sha256"] != TARGETS[module] or
            probe["probe_source_sha256"] != sha((ROOT / "drivers/rmnet-ctl/tests/ipa_abi_probe.c").read_bytes()) or
            probe["source_manifest_sha256"] != sha((ROOT / "references/nx809j-rmnet-ipa-abi/sources.json").read_bytes())):
            raise ValueError("IPA probe evidence identity mismatch")
        for symbol in list(result["without_source_crc"]):
            if symbol not in probe["checks"]:
                continue
            check = probe["checks"][symbol]
            if not check["stock_provider_match"] or check["stock_import_crc"] != check["stock_provider_crc"]:
                raise ValueError("IPA provider mismatch: " + symbol)
            kind = "type_probe" if check["probe_match"] else "stock_provider_only"
            result["matched"][symbol] = {"kind": kind, "crc": check["stock_import_crc"],
                                         "probe_crc": check["probe_crc"], "report": probe_path}
        result["report_sha256"][probe_path] = sha((ROOT / probe_path).read_bytes())
    result["source_object_crc_matches"] = result.pop("source_crc_matches")
    result["type_probe_crc_matches"] = sum(x["kind"] == "type_probe" for x in result["matched"].values())
    result["stock_provider_only"] = sorted(n for n, x in result["matched"].items()
                                            if x["kind"] == "stock_provider_only")
    result["without_source_crc"] = sorted((set(result["without_source_crc"]) -
                                            result["matched"].keys()) |
                                           set(result["stock_provider_only"]))
    result["scope"] = ("Source-built object CRCs, type-only probes and stock provider evidence are separate. "
                       "Matching CRCs do not establish complete driver equivalence.")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    for module in TARGETS:
        result = collect(args.stock_dir, module)
        (args.output_dir / f"{module}-source-crc-audit.json").write_text(
            json.dumps(result, indent=2, sort_keys=True) + "\n")
        print(module, result["source_object_crc_matches"], "source objects,",
              result["type_probe_crc_matches"], "type probes,", len(result["stock_provider_only"]), "stock only")


if __name__ == "__main__":
    main()
