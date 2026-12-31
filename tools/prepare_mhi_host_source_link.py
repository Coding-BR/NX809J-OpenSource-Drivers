#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify source-built MHI import providers and write Kbuild link metadata."""
import argparse
import hashlib
import json
from pathlib import Path

from compare_ledtrig_functions import inspect as functions
from compare_module_kcfi import inspect as kcfi
from prepare_qrtr_gunyah_source_link import kernel_exports, versions


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("kernel-source", "kernel-out", "manifest", "stock-dir", "pci-object",
                 "ipc-ko", "ipc-report", "output", "report"):
        parser.add_argument("--" + name, required=True, type=Path)
    a = parser.parse_args()
    wanted = versions(a.stock_dir / "mhi.ko", "--show-modversions")
    if len(wanted) != 134:
        raise SystemExit("Unexpected MHI import count")
    records = {}
    for source, row in json.loads(a.manifest.read_text()).items():
        if sha(a.kernel_source / source) != row["sha256"]:
            raise SystemExit("Kernel source hash mismatch: " + source)
        obj = a.kernel_out / Path(source).with_suffix(".o")
        exports = kernel_exports(obj)
        for name in row["symbols"]:
            crc, kind, namespace = exports[name]
            if name in records or wanted.get(name) != crc:
                raise SystemExit("Kernel CRC mismatch: " + name)
            records[name] = dict(crc=crc, owner="vmlinux", kind=kind,
                                 namespace=namespace, source=source, source_sha256=row["sha256"],
                                 source_url=row["upstream_url"])
    ipc_report = json.loads(a.ipc_report.read_text())
    if ipc_report["candidate_sha256"] != sha(a.ipc_ko) or not ipc_report["normalized_runtime_match"]:
        raise SystemExit("IPC provider report does not match the source build")
    providers = [
        ("pci-msm-drv", a.pci_object, "pci-msm-drv.ko",
         ("msm_pcie_allow_l1", "msm_pcie_prevent_l1"), kernel_exports(a.pci_object)),
        ("qcom_ipc_logging", a.ipc_ko, "qcom_ipc_logging.ko",
         ("ipc_log_context_create", "ipc_log_context_destroy", "ipc_log_string"),
         {name: (crc, kind, ns) for crc, name, _, kind, ns in
          (line.split("\t") for line in (a.ipc_ko.parent / "Module.symvers").read_text().splitlines())}),
    ]
    for owner, obj, stock_name, names, exports in providers:
        old, new = functions(a.stock_dir / stock_name), functions(obj)
        old_kcfi, new_kcfi = kcfi(a.stock_dir / stock_name), kcfi(obj)
        for name in names:
            crc, kind, namespace = exports[name]
            if (name in records or wanted.get(name) != crc or
                    old[name]["raw_sha256"] != new[name]["raw_sha256"] or
                    not old_kcfi.get(name) or old_kcfi[name] != new_kcfi.get(name)):
                raise SystemExit("Provider function or CRC mismatch: " + name)
            records[name] = dict(crc=crc, owner=owner, kind=kind, namespace=namespace,
                                 provider_object_sha256=sha(obj),
                                 function_sha256=new[name]["raw_sha256"], kcfi=new_kcfi[name])
    if records.keys() != wanted.keys():
        raise SystemExit("Unresolved imports: " + str(sorted(wanted.keys() - records.keys())))
    a.output.write_text("".join(f"{r['crc']}\t{n}\t{r['owner']}\t{r['kind']}\t{r['namespace']}\n"
                                for n, r in sorted(records.items())))
    a.report.write_text(json.dumps({"symbols": records}, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
