#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Prepare a diagnostic QCACLD3 link table with explicit source provenance."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess

from assemble_source_module_symvers import module_exports, versions
from compare_ledtrig_functions import inspect as functions
from compare_module_kcfi import inspect as kcfi
from prepare_qrtr_gunyah_source_link import kernel_exports


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("stock-dir", "cnss2", "cnss2-summary", "output", "report"):
        p.add_argument("--" + name, type=Path, required=True)
    for name in ("kernel-source", "kernel-out", "kernel-manifest"):
        p.add_argument("--" + name, type=Path)
    p.add_argument("--cfg80211", type=Path)
    p.add_argument("--cfg80211-audit", type=Path)
    p.add_argument("--verified-provider", action="append", default=[], metavar="NAME=KO=REPORT")
    a = p.parse_args()
    stock = a.stock_dir / "qca_cld3_peach_v2.ko"
    if sha(stock) != "e3c69b594beddb512a73f3e79df21f3f59a8b4037ebab7af013f9b5923c207c2":
        raise SystemExit("Unexpected QCACLD3 baseline")
    proof = json.loads(a.cnss2_summary.read_text())
    if (proof.get("state") != "offline_source_linked_match" or
            proof.get("candidate_sha256") != sha(a.cnss2) or
            proof.get("source_import_counts") != {"source_built_kernel": 224, "source_built_module_export": 148}):
        raise SystemExit("CNSS2 source audit does not match the supplied module")
    wanted = versions(stock, "--show-modversions")
    deps = subprocess.check_output(["modinfo", "-F", "depends", str(stock)], text=True).strip().split(",")
    entries = {}
    partial = {}
    if bool(a.cfg80211) != bool(a.cfg80211_audit):
        raise SystemExit("Both cfg80211 arguments are required")
    if a.cfg80211:
        proof = json.loads(a.cfg80211_audit.read_text())
        if ("cfg80211" not in deps or proof.get("state") != "offline_partial_source_provider"
                or proof.get("stock_sha256") != sha(a.stock_dir / "cfg80211.ko")
                or proof.get("candidate_sha256") != sha(a.cfg80211)
                or proof.get("qca_sha256") != sha(stock)
                or len(proof.get("symbols", {})) != 43):
            raise SystemExit("Unverified partial cfg80211 provider")
        partial["cfg80211"] = (a.cfg80211, proof)
    verified = {}
    for spec in a.verified_provider:
        name, obj, report = spec.split("=", 2)
        obj, report = Path(obj), Path(report)
        proof = json.loads(report.read_text())
        if (name not in deps or name == "cnss2" or name in verified or name in partial or
                proof.get("state") != "offline_source_match" or
                proof.get("stock_sha256") != sha(a.stock_dir / (name + ".ko")) or
                proof.get("candidate_sha256") != sha(obj) or
                not proof.get("normalized_runtime_match") or not proof.get("versions_match")):
            raise SystemExit("Unverified module provider: " + name)
        verified[name] = (obj, proof)
    for owner in deps:
        original = a.stock_dir / (owner + ".ko")
        obj = (a.cnss2 if owner == "cnss2" else
               partial.get(owner, verified.get(owner, (original,)))[0])
        scoped = {}
        if owner in verified:
            proof = verified[owner][1]
            old, new = functions(original), functions(obj)
            old_kcfi, new_kcfi = kcfi(original), kcfi(obj)
            for name in wanted:
                data = proof.get("verified_data_exports", {}).get(name)
                if data:
                    scoped[name] = dict(data_sha256=data["sha256"], relocations=data["relocations"])
                elif (name in old and name in new and old[name]["raw_sha256"] == new[name]["raw_sha256"]
                      and old_kcfi.get(name) and old_kcfi[name] == new_kcfi.get(name)):
                    scoped[name] = dict(function_sha256=new[name]["raw_sha256"], kcfi=new_kcfi[name])
        for name, crc, kind, ns in module_exports(obj):
            if name not in wanted:
                continue
            if name in entries or wanted[name] != crc:
                raise SystemExit("Duplicate or mismatched provider: " + name)
            if owner in partial:
                row = partial[owner][1]["symbols"].get(name)
                if not row or (row["crc"], row["kind"], row["namespace"]) != (crc, kind, ns):
                    raise SystemExit("Partial provider export mismatch: " + name)
                scoped[name] = dict(direct_match=row["direct_match"], kcfi_match=row["kcfi_match"],
                                    table_resolved_match=row["table_resolved_match"])
            if owner in verified and name not in scoped:
                raise SystemExit("Missing scoped export proof: " + owner + "/" + name)
            entries[name] = dict(crc=crc, owner=owner, kind=kind, namespace=ns,
                                 state=("source_audited_cnss2" if owner == "cnss2" else
                                        "source_built_module" if owner in verified else
                                        "source_built_partial_module" if owner in partial else "stock_diagnostic"),
                                 **scoped.get(name, {}))
    kernel_args = (a.kernel_source, a.kernel_out, a.kernel_manifest)
    if any(kernel_args) and not all(kernel_args):
        raise SystemExit("All kernel arguments are required together")
    if all(kernel_args):
        for obj, row in json.loads(a.kernel_manifest.read_text()).items():
            for src, item in [(row["source"], row), *row.get("included_sources", {}).items()]:
                if sha(a.kernel_source / src) != item["sha256"]:
                    raise SystemExit("Kernel source hash mismatch: " + src)
            exports = kernel_exports(a.kernel_out / obj)
            for name, expected in row["symbols"].items():
                crc, kind, ns = exports[name]
                if name in entries or wanted.get(name) != expected or crc != expected:
                    raise SystemExit("Kernel export mismatch: " + name)
                entries[name] = dict(crc=crc, owner="vmlinux", kind=kind, namespace=ns,
                                     state="source_built_kernel", source=row["source"])
    for name, crc in wanted.items():
        if name not in entries:
            # The kernel's export class and namespace are not established here.
            # This entry is for diagnostic linking only.
            entries[name] = dict(crc=crc, owner="vmlinux", kind="EXPORT_SYMBOL",
                                 namespace="", state="stock_kernel_diagnostic")
    counts = Counter(r["state"] for r in entries.values())
    if len(wanted) != 595 or counts["source_audited_cnss2"] != 66:
        raise SystemExit("Unexpected QCACLD3 import coverage: " + str(counts))
    with a.output.open("x") as stream:
        for name, r in sorted(entries.items()):
            stream.write("\t".join((r["crc"], name, r["owner"], r["kind"], r["namespace"])) + "\n")
    with a.report.open("x") as stream:
        json.dump(dict(stock_sha256=sha(stock), cnss2_sha256=sha(a.cnss2),
                       counts=dict(counts), symbols=entries), stream, indent=2, sort_keys=True)
        stream.write("\n")


if __name__ == "__main__":
    main()
