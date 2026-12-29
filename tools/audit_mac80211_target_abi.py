#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Audit the offline mac80211 candidate against the NX809J stock modules."""
import argparse
import json
import os
from pathlib import Path
import subprocess

from compare_module_versions import compare, digest, versions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stock", "candidate", "cfg-provider"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--btf-base", type=Path)
    args = parser.parse_args()
    stock_imports = versions(args.stock, "--show-modversions")
    candidate_imports = versions(args.candidate, "--show-modversions")
    stock_exports = versions(args.stock, "--show-exports")
    candidate_exports = versions(args.candidate, "--show-exports")
    cfg_exports = versions(args.cfg_provider, "--show-exports")
    imports = compare(stock_imports, candidate_imports)
    exports = compare(stock_exports, candidate_exports)
    extra = {name: {"candidate": candidate_imports[name], "stock_cfg": cfg_exports.get(name)}
             for name in imports["candidate_only"]}
    errors = []
    if imports["crc_differences"]:
        errors.append("Shared import CRCs differ")
    if imports["stock_only"] != ["cancel_delayed_work_sync", "delayed_work_timer_fn"]:
        errors.append("Unexpected missing imports")
    if set(extra) != {"wiphy_delayed_work_pending"}:
        errors.append("Unexpected additional imports")
    if any(v["candidate"] != v["stock_cfg"] for v in extra.values()):
        errors.append("Additional import does not match stock cfg80211")
    if exports["stock_only"] or exports["candidate_only"] or exports["crc_differences"]:
        errors.append("Export ABI differs")
    if len(exports["matching"]) != 142 or candidate_exports.get(
            "ieee802_11_parse_elems_full") != "0x8be0daf5":
        errors.append("Unexpected target export set or parser CRC")
    report = {
        "scope": "Offline ABI comparison. Runtime behavior and loading are unverified.",
        "stock_sha256": digest(args.stock),
        "candidate_sha256": digest(args.candidate),
        "stock_cfg_sha256": digest(args.cfg_provider),
        "imports": {"stock_count": imports["stock_count"],
                    "candidate_count": imports["candidate_count"],
                    "matching_count": len(imports["matching"]),
                    "stock_only": imports["stock_only"],
                    "additional": extra, "crc_differences": imports["crc_differences"]},
        "exports": {"stock_count": exports["stock_count"],
                    "candidate_count": exports["candidate_count"],
                    "matching_count": len(exports["matching"]),
                    "crc_differences": exports["crc_differences"],
                    "parser_crc": candidate_exports.get("ieee802_11_parse_elems_full")},
        "errors": errors,
    }
    if args.btf_base:
        env = {**os.environ, "LC_ALL": "C"}
        result = subprocess.run(["bpftool", "-B", str(args.btf_base), "btf", "dump",
                                 "file", str(args.candidate), "format", "raw"],
                                stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                                text=True, env=env)
        report["btf"] = {"base_sha256": digest(args.btf_base),
                         "host_parse_ok": result.returncode == 0}
        if result.returncode:
            errors.append("Host BTF parsing failed: " + result.stderr.strip())
    print(json.dumps(report, indent=2))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
