#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify CNSS2 import providers, retaining explicit stock-only diagnostic entries."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

from assemble_source_module_symvers import module_exports, versions
from compare_ledtrig_functions import inspect as functions
from compare_module_kcfi import inspect as kcfi
from prepare_qrtr_gunyah_source_link import kernel_exports


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "kernel-out", "manifest", "stock-dir", "mhi",
                 "mhi-report", "pci-object", "pci-export-object", "ipc", "output", "report"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--verified-provider", action="append", default=[],
                        metavar="NAME=KO=REPORT")
    a = parser.parse_args()
    stock = a.stock_dir / "cnss2.ko"
    if sha(stock) != "c5d0df2847437956770935f7d30c625d8c503d49e4c5c711ffb71b3a6f9542aa":
        raise SystemExit("Unexpected CNSS2 baseline")
    wanted = versions(stock, "--show-modversions")
    records = {}

    def add(name, crc, owner, kind, namespace, **evidence):
        if name in records or wanted.get(name) != crc:
            raise SystemExit("Duplicate or mismatched import: " + name)
        records[name] = dict(crc=crc, owner=owner, kind=kind, namespace=namespace, **evidence)

    for obj, row in json.loads(a.manifest.read_text()).items():
        for src, entry in [(row["source"], row), *row.get("included_sources", {}).items()]:
            if sha(a.kernel_source / src) != entry["sha256"]:
                raise SystemExit("Source hash mismatch: " + src)
        exports = kernel_exports(a.kernel_out / obj)
        for name, expected in row["symbols"].items():
            crc, kind, ns = exports[name]
            if crc != expected:
                raise SystemExit("Kernel CRC mismatch: " + name)
            add(name, crc, "vmlinux", kind, ns, state="source_built_kernel",
                source=row["source"], source_sha256=row["sha256"])

    proof = json.loads(a.mhi_report.read_text())
    if (proof.get("candidate_sha256") != sha(a.mhi) or
            proof.get("state") != "offline_source_linked_match" or
            proof.get("matching_function_bytes") != 215):
        raise SystemExit("Unverified MHI build")

    compiled = {"mhi": (a.mhi, dict((n, (c, k, ns)) for n, c, k, ns in module_exports(a.mhi))),
                "pci-msm-drv": (a.pci_object, kernel_exports(a.pci_export_object)),
                "qcom_ipc_logging": (a.ipc, dict((n, (c, k, ns)) for n, c, k, ns in module_exports(a.ipc)))}
    owners = ("qcom_ipc_logging", "qcom_ramdump", "memory_dump_v2", "minidump",
              "smem", "cnss_utils", "cnss_prealloc", "cnss_plat_ipc_qmi_svc",
              "mhi", "pinctrl-msm", "cmd-db", "qcom_aoss", "wlan_firmware_service",
              "qmi_helpers", "pci-msm-drv")
    verified = {}
    for spec in a.verified_provider:
        owner, obj, report = spec.split("=", 2)
        obj, report = Path(obj), Path(report)
        if owner not in owners or owner in compiled or owner in verified:
            raise SystemExit("Invalid or duplicate provider: " + owner)
        proof = json.loads(report.read_text())
        if (proof.get("state") != "offline_source_match" or
                proof.get("candidate_sha256") != sha(obj) or
                not proof.get("normalized_runtime_match") or
                not proof.get("versions_match") or not proof.get("exports_match") or
                proof.get("matching_raw_functions") != proof.get("function_count") or
                proof.get("matching_export_count") != len(proof.get("stock_exports", {}))):
            raise SystemExit("Unverified source provider: " + owner)
        verified[owner] = (obj, proof, dict((n, (c, k, ns))
                           for n, c, k, ns in module_exports(obj)))
    for owner in owners:
        original = a.stock_dir / (owner + ".ko")
        original_exports = list(module_exports(original))
        names = [n for n, _, _, _ in original_exports if n in wanted]
        # No provider is inferred from a CRC alone. Require an actual export
        # and compare function bytes and KCFI for each source-scoped provider.
        if owner in compiled:
            obj, exports = compiled[owner]
            old, new = functions(original), functions(obj)
            old_kcfi, new_kcfi = kcfi(original), kcfi(obj)
            for name in names:
                if (name not in exports or name not in old or name not in new or
                        old[name]["raw_sha256"] != new[name]["raw_sha256"] or
                        not old_kcfi.get(name) or old_kcfi[name] != new_kcfi.get(name)):
                    raise SystemExit("Unverified source function: " + name)
                crc, kind, ns = exports[name]
                add(name, crc, owner, kind, ns, state="source_built_module_export",
                    object_sha256=sha(obj), function_sha256=new[name]["raw_sha256"],
                    kcfi=new_kcfi[name])
        elif owner in verified:
            obj, proof, exports = verified[owner]
            if proof.get("stock_sha256") != sha(original):
                raise SystemExit("Provider baseline mismatch: " + owner)
            old, new = functions(original), functions(obj)
            old_kcfi, new_kcfi = kcfi(original), kcfi(obj)
            for name in names:
                data = proof.get("verified_data_exports", {}).get(name)
                if data:
                    details = dict(data_sha256=data["sha256"], data_relocations=data["relocations"])
                elif (name in old and name in new and old[name]["raw_sha256"] == new[name]["raw_sha256"]
                      and old_kcfi.get(name) and old_kcfi[name] == new_kcfi.get(name)):
                    details = dict(function_sha256=new[name]["raw_sha256"], kcfi=new_kcfi[name])
                else:
                    raise SystemExit("Missing scoped export proof: " + owner + "/" + name)
                crc, kind, ns = exports[name]
                add(name, crc, owner, kind, ns, state="source_built_module_export",
                    object_sha256=sha(obj), **details)
        else:
            for name, crc, kind, ns in original_exports:
                if name in wanted:
                    add(name, crc, owner, kind, ns, state="stock_diagnostic_only",
                        stock_sha256=sha(original))
    if records.keys() != wanted.keys():
        raise SystemExit("Unresolved imports: " + str(sorted(wanted.keys() - records.keys())))
    counts = Counter(r["state"] for r in records.values())
    if counts["source_built_kernel"] != 224 or sum(counts.values()) != 372:
        raise SystemExit("Unexpected coverage: " + str(counts))
    if len(verified) == len(owners) - len(compiled) and counts != {
            "source_built_kernel": 224, "source_built_module_export": 148}:
        raise SystemExit("Incomplete full provider coverage: " + str(counts))
    with a.output.open("x") as stream:
        for name, r in sorted(records.items()):
            stream.write("\t".join((r["crc"], name, r["owner"], r["kind"], r["namespace"])) + "\n")
    with a.report.open("x") as stream:
        json.dump(dict(stock_sha256=sha(stock), counts=dict(counts), symbols=records),
                  stream, indent=2, sort_keys=True)
        stream.write("\n")


if __name__ == "__main__":
    main()
